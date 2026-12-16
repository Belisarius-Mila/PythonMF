"""Constrained in-memory edits. Never unpack to disk or launch an Office app."""
import io
import posixpath
import re
import subprocess
import sys
import zipfile
from xml.dom import minidom
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

from . import MAX_DOCUMENT
from .message import CONTROL

MAX_BYTES = MAX_DOCUMENT
MAX_TEXT = 32_000
TYPES = {
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "pdf": "application/pdf",
    "txt": "text/plain",
}
OUTPUTS = {"upraveno." + ext: mime for ext, mime in TYPES.items()}
WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
SHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML = "http://www.w3.org/XML/1998/namespace"
NUMBER = re.compile(r"-?(?:0|[1-9]\d{0,14})(?:\.\d{1,15})?", re.ASCII)
FORMULA_TOKEN = re.compile(r"[A-Za-z]{1,3}\d{1,7}|(?:SUM|MIN|MAX|AVERAGE|COUNT)\(|[0-9.,():+*/ $-]")


def require(ok):
    if not ok:
        raise ValueError("unsupported document")


def package(raw, ext):
    """Only passive XML packages with known relationships, never embedded objects."""
    require(raw.startswith(b"PK\x03\x04"))
    parts = {}
    total = nodes = 0
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(0 < len(z.infolist()) <= 128)
        for info in z.infolist():
            name = info.filename
            total += info.file_size
            require(total <= 8_000_000 and info.file_size <= 3_000_000
                    and info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    and not info.flag_bits & 1 and name == info.orig_filename
                    and not name.startswith("/") and "\\" not in name
                    and all(p not in ("", ".", "..") for p in name.rstrip("/").split("/")))
            if info.is_dir():
                continue
            require(name.lower() not in {v.lower() for v in parts})
            require(name in {"[Content_Types].xml", "_rels/.rels"} or re.fullmatch(
                r"docProps/(?:app|core|custom|meta)\.xml|(?:word|xl)/(?:_rels/[\w.]+\.rels|"
                r"(?:document|styles|stylesWithEffects|settings|webSettings|fontTable|numbering|"
                r"footnotes|endnotes|header\d+|footer\d+|workbook|sharedStrings|calcChain|"
                r"theme/theme\d+|worksheets/sheet\d+)\.xml)", name))
            value = z.read(info)
            require(len(value) == info.file_size)
            text = value.decode("utf-8-sig")
            require("\x00" not in text and "<!" not in text
                    and not re.search(r"<\?(?!xml\s)", text, re.I)
                    and not re.search(r"<\?xml[^?]*encoding\s*=\s*['\"](?!utf-8['\"])", text, re.I))
            root = ET.fromstring(value)
            for tag in root.iter():
                nodes += 1
                require(nodes <= 80000)
                local = tag.tag.split("}")[-1]
                if local == "workbookProtection" and not tag.attrib:
                    continue
                require(local not in {"object", "oleObject", "altChunk", "fldSimple", "instrText",
                                      "ins", "del", "hyperlink", "dataValidations", "externalReferences",
                                      "sheetProtection", "workbookProtection", "documentProtection",
                                      "conditionalFormatting", "definedName", "webPublishItems"})
                if local == "Relationship":
                    target = tag.get("Target", "")
                    # The macOS Word exporter stores passive metadata one level above word/.
                    if (name=="word/_rels/document.xml.rels" and target=="../docProps/meta.xml"
                            and tag.get("Type")==REL+"/customXml" and tag.get("TargetMode","Internal")=="Internal"
                            and "docProps/meta.xml" in z.namelist()):
                        continue
                    require(tag.get("TargetMode", "Internal") == "Internal"
                            and re.fullmatch(r"/?[a-zA-Z0-9._/-]+",target) and ".." not in target
                            and "//" not in target
                            and not re.search("external|macro|oleObject|package$|attachedTemplate", tag.get("Type",""), re.I))
                if local in {"Default","Override"}:
                    require(not re.search("vba|macro|activex|oleobject",tag.get("ContentType",""),re.I))
            parts[name] = value
    main = "word/document.xml" if ext == "docx" else "xl/workbook.xml"
    require(main in parts and "_rels/.rels" in parts and "[Content_Types].xml" in parts)
    require(any(n.get("PartName") == "/" + main and n.get("ContentType") == TYPES[ext]+".main+xml"
                for n in ET.fromstring(parts["[Content_Types].xml"])))
    require([n.get("Target","").lstrip("/") for n in ET.fromstring(parts["_rels/.rels"])
             if n.get("Type") == REL + "/officeDocument"] == [main])
    return parts


def archive(parts):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path, data in parts.items():
            z.writestr(path, data)
    require(out.tell() <= MAX_BYTES)
    return out.getvalue()


def plain_word(text):
    """Make an editable copy of extracted PDF text without copying PDF actions."""
    lines = "".join('<w:p><w:r><w:t xml:space="preserve">' + escape(t) + '</w:t></w:r></w:p>'
                    for t in text.split("\n"))
    return archive({
        "[Content_Types].xml": '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Override PartName="/word/document.xml" ContentType="'+TYPES["docx"]+'.main+xml"/></Types>',
        "_rels/.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="'+REL+'/officeDocument" Target="word/document.xml"/></Relationships>',
        "word/document.xml": '<w:document xmlns:w="'+WORD+'"><w:body>'+lines+'</w:body></w:document>'})


def pdf_text(raw):
    require(raw.startswith(b"%PDF-") and b"%%EOF" in raw[-1024:])
    # No paths, password guesses, JavaScript, or rendering. Bound parser lifetime.
    program = """
import io, resource, sys
resource.setrlimit(resource.RLIMIT_CPU, (6, 6))
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
if sys.platform == 'linux':
    resource.setrlimit(resource.RLIMIT_AS, (400_000_000,400_000_000))
from pdfminer.high_level import extract_text
from pdfminer.pdfpage import PDFPage
data=sys.stdin.buffer.read()
pages=list(PDFPage.get_pages(io.BytesIO(data),maxpages=21,check_extractable=True))
if not 0<len(pages)<=20: sys.exit(1)
s=extract_text(io.BytesIO(data)).replace('\\f','\\n').strip()
if len(s)>32000 or not s or '(cid:' in s: sys.exit(1)
sys.stdout.buffer.write(s.encode())
"""
    result = subprocess.run([sys.executable, "-I", "-B", "-c", program], input=raw,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={}, timeout=10,
                            cwd="/", check=True)
    return result.stdout.decode()


def elements(node, ns, name):
    return node.getElementsByTagNameNS(ns, name)


def content(node):
    return "".join(child.data for child in node.childNodes if child.nodeType == child.TEXT_NODE)


def strings(node, namespace):
    return "".join(content(t) for t in elements(node, namespace, "t"))


def word_lines(paragraph):
    """Keep hard line breaks in the XML, even inside a single formatted run."""
    lines = [[]]
    for node in elements(paragraph, WORD, "*"):
        name = node.localName
        require(name not in {"p", "tab", "fldChar", "vanish"})
        if name in {"br", "cr"}:
            require(node.parentNode.namespaceURI == WORD and node.parentNode.localName == "r"
                    and not node.hasChildNodes()
                    and node.getAttributeNS(WORD, "type") in ("", "textWrapping"))
            lines.append([])
        elif name == "t":
            lines[-1].append(node)
    return lines


def column(n):
    return (column((n-1)//26) if n > 26 else "") + chr(65+(n-1)%26)


class Document:
    def __init__(self, ext, raw):
        require(ext in TYPES and 0 < len(raw) <= MAX_BYTES)
        self.ext, self.raw = ext, raw
        self.values, self.locations, self.trees = {}, {}, {}
        self.sheets, self.numbers, self.formulas = [], [], []
        if ext in ("txt", "pdf"):
            if ext == "txt":
                # Bound allocation before splitting. Allow UTF-8 BOM, four-byte characters and CRLF.
                require(len(raw) <= 3 + 4 * MAX_TEXT + 2 * 1499 and raw.count(b"\n") < 1500)
            text = pdf_text(raw) if ext == "pdf" else raw.decode("utf-8-sig")
            self.values = {str(i):p for i,p in enumerate(text.replace("\r\n","\n").split("\n"),1)}
        else:
            self.parts = package(raw, ext)
            if ext == "docx":
                self._word()
            else:
                self._excel()
        require(0 < len(self.values) <= 1500 and any(v.strip() for v in self.values.values()))
        require(sum(map(len, self.values.values())) <= MAX_TEXT
                and all(not CONTROL.search(v) for v in self.values.values()))

    def _tree(self, name):
        doc = minidom.parseString(self.parts[name])
        self.trees[name] = doc
        return doc

    def _word(self):
        doc = self._tree("word/document.xml")
        require(doc.documentElement.namespaceURI == WORD and doc.documentElement.localName == "document")
        for i, p in enumerate(elements(doc, WORD, "p"), 1):
            lines = word_lines(p)
            for j, runs in enumerate(lines, 1):
                if runs:
                    key = str(i) if len(lines) == 1 else f"{i}.{j}"
                    self.locations[key] = runs
                    self.values[key] = "".join(map(content, runs))

    def _excel(self):
        book = self._tree("xl/workbook.xml")
        rels = ET.fromstring(self.parts["xl/_rels/workbook.xml.rels"])
        require(book.documentElement.namespaceURI == SHEET and book.documentElement.localName == "workbook")
        shared = []
        if "xl/sharedStrings.xml" in self.parts:
            pool = minidom.parseString(self.parts["xl/sharedStrings.xml"])
            shared = [strings(i,SHEET) for i in elements(pool,SHEET,"si")]
        for n, sheet in enumerate(elements(book,SHEET,"sheet"),1):
            rid = sheet.getAttributeNS(REL, "id")
            target, = [v.get("Target") for v in rels if v.get("Id")==rid and v.get("Type")==REL+"/worksheet"]
            path = posixpath.join("xl",target).lstrip("/")
            require(re.fullmatch(r"xl/worksheets/sheet\d+\.xml",path) and path not in self.trees
                    and sheet.getAttribute("state") in ("","visible"))
            self.sheets.append(sheet.getAttribute("name"))
            doc = self._tree(path)
            require(doc.documentElement.namespaceURI == SHEET and doc.documentElement.localName == "worksheet")
            rows = elements(doc,SHEET,"row")
            require(len(rows)<=1000 and not elements(doc,SHEET,"mergeCell"))
            for col in elements(doc,SHEET,"col"):
                require(col.getAttribute("hidden") not in {"1","true"})
            width, seen = 0, set()
            for row in rows:
                index = row.getAttribute("r")
                require(re.fullmatch("[1-9][0-9]{0,6}",index) and index not in seen
                        and row.getAttribute("hidden") not in {"1","true"})
                seen.add(index)
                for cell in elements(row,SHEET,"c"):
                    addr = cell.getAttribute("r")
                    matched = re.fullmatch("([A-Z]{1,2})"+index,addr)
                    require(matched)
                    width = max(width, self._index(matched[1]))
                    key = f"{n}!{addr}"
                    require(key not in self.values)
                    self.locations[key] = (row,cell)
                    self.values[key] = self._cell(cell, shared, key)
            require(width <= 80 and width*len(rows)<=1500)
            for row in rows:
                for i in range(1,width+1):
                    key = f'{n}!{column(i)}{row.getAttribute("r")}'
                    self.values.setdefault(key,"")
                    self.locations.setdefault(key,(row,None))
        require(set(p for p in self.parts if p.startswith("xl/worksheets/")) <= self.trees.keys())

    @staticmethod
    def _index(col):
        return sum((ord(c)-64)*26**i for i,c in enumerate(reversed(col)))

    def _cell(self, cell, shared, key):
        kind = cell.getAttribute("t")
        formulas = elements(cell,SHEET,"f")
        if formulas:
            formula = content(formulas[0])
            require(len(formulas)==1 and len(formula)<=200 and formula
                    and not formulas[0].hasAttributes()
                    and not FORMULA_TOKEN.sub("", formula))
            self.formulas.append(key)
            return "="+formula
        values = elements(cell,SHEET,"v")
        value = content(values[0]) if values else ""
        if kind == "s":
            require(value.isdigit() and int(value)<len(shared))
            return shared[int(value)]
        if kind == "inlineStr":
            return strings(cell,SHEET)
        require(kind in ("n",""))
        if value:
            require(re.fullmatch(r"-?\d+(\.\d+)?([Ee][+-]?\d+)?",value))
            self.numbers.append(key)
        return value

    def _write_cell(self, key, text, number):
        row, cell = self.locations[key]
        doc = row.ownerDocument
        def create(name):
            return doc.createElementNS(SHEET,(row.prefix+":" if row.prefix else "")+name)
        if cell is None:
            addr = key.split("!")[1]
            cell = create("c")
            cell.setAttribute("r",addr)
            idx = self._index(addr.rstrip("0123456789"))
            after = next((c for c in elements(row,SHEET,"c")
                          if self._index(c.getAttribute("r").rstrip("0123456789"))>idx),None)
            row.insertBefore(cell, after)
        while cell.firstChild:
            cell.removeChild(cell.firstChild)
        cell.setAttribute("t","n" if number else "inlineStr")
        node = create("v" if number else "t")
        if number:
            cell.appendChild(node)
        else:
            cell.appendChild(create("is")).appendChild(node)
            node.setAttributeNS(XML, "xml:space", "preserve")
        node.appendChild(doc.createTextNode(text))

    def payload(self):
        return dict(format=self.ext, values=self.values, sheets=self.sheets, numeric=self.numbers,
                    read_only_formulas=self.formulas)

    def edited(self, changes):
        """Apply an allowlisted delta and verify the actual round trip, including untouched data."""
        expected, numbers, seen = dict(self.values), set(self.numbers), set()
        require(isinstance(changes,list) and 1 <= len(changes) <= 200)
        for change in changes:
            require(isinstance(change,dict) and set(change)=={"id","value","number"})
            key,text,number = (change[k] for k in ("id","value","number"))
            require(key in expected and key not in self.formulas and key not in seen
                    and type(number) is bool and isinstance(text,str) and len(text)<=5000
                    and "\n" not in text and not CONTROL.search(text)
                    and (not number or (self.ext=="xlsx" and NUMBER.fullmatch(text))))
            seen.add(key)
            expected[key] = text
            if self.ext == "docx":
                runs = self.locations[key]
                for i, run in enumerate(runs):
                    while run.firstChild:
                        run.removeChild(run.firstChild)
                    if i==0:
                        run.setAttributeNS(XML, "xml:space", "preserve")
                        run.appendChild(run.ownerDocument.createTextNode(text))
            if self.ext == "xlsx":
                require(not text.lstrip().startswith("="))
                (numbers.add if number else numbers.discard)(key)
                self._write_cell(key,text,number)
        require(expected != self.values or numbers != set(self.numbers))
        ext = "docx" if self.ext=="pdf" else self.ext
        if self.ext in ("txt","pdf"):
            text = "\n".join(expected.values())
            raw = plain_word(text) if self.ext=="pdf" else text.encode("utf-8")
        else:
            if self.formulas:
                for key in self.formulas:
                    cell = self.locations[key][1]
                    for cache in list(elements(cell,SHEET,"v")):
                        cell.removeChild(cache)
                for calc in elements(self.trees["xl/workbook.xml"],SHEET,"calcPr"):
                    calc.setAttribute("fullCalcOnLoad","1")
            parts = dict(self.parts)
            parts.update({path:doc.toxml(encoding="utf-8") for path,doc in self.trees.items()})
            raw = archive(parts)
        reopened = Document(ext, raw)
        require(reopened.values==expected and set(reopened.numbers)==numbers
                and reopened.formulas==self.formulas and reopened.sheets==self.sheets)
        return ("upraveno."+ext,raw), reopened.payload()
