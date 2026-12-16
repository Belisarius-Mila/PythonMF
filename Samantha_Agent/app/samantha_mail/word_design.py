"""A bounded DOCX redesign. The model picks roles, never XML, fonts or paths."""
from .message import CONTROL
from .office import Document, WORD, archive, elements, require

# Font, size in half-points, colour, space before/after in twips.
PALETTE = {
    "title": ("Cambria", 48, "173552", 0, 60),
    "subtitle": ("Calibri", 26, "09685F", 0, 80),
    "section": ("Calibri", 26, "11685E", 180, 90),
    "position": ("Calibri", 23, "173552", 100, 40),
    "detail": ("Calibri", 20, "41576B", 0, 55),
    "profile": ("Calibri", 23, "095B55", 100, 110),
    "body": ("Calibri", 22, "213347", 0, 65),
    "blank": ("Calibri", 10, "213347", 0, 0),
}
ROLES = ("title", "subtitle", "section", "position", "detail")


def _element(doc, tag, **attrs):
    child = doc.createElementNS(WORD, "w:"+tag)
    for k, v in attrs.items():
        child.setAttributeNS(WORD, "w:"+k, str(v))
    return child


def _properties(parent, tag):
    matches = [c for c in parent.childNodes if c.namespaceURI == WORD and c.localName == tag]
    require(len(matches) <= 1)
    if matches:
        return matches[0]
    props = _element(parent.ownerDocument, tag)
    parent.insertBefore(props, parent.firstChild)
    return props


def _set(props, nodes, order):
    """Replace only managed properties, retaining numbering, emphasis and section data."""
    ranks = {k:i for i,k in enumerate(order.split())}
    for name, node in nodes.items():
        for old in list(props.childNodes):
            if old.namespaceURI == WORD and old.localName == name:
                props.removeChild(old)
        if node is not None:
            after = next((c for c in props.childNodes if c.namespaceURI == WORD
                          and ranks.get(c.localName, len(ranks)) > ranks[name]), None)
            props.insertBefore(node, after)


def _style(doc, style, role):
    font, size, colour, _, _ = PALETTE[role]
    changes = {"rFonts":_element(doc,"rFonts",ascii=font,hAnsi=font,cs=font),
               "sz":_element(doc,"sz",val=size), "szCs":_element(doc,"szCs",val=size),
               "color":_element(doc,"color",val=colour)}
    if role in ("title", "section", "position"):
        changes["b"] = _element(doc,"b")
    _set(style,changes,"rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow "
         "emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs "
         "highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish "
         "oMath rPrChange")


def _line_runs(paragraph):
    """Split runs, never paragraphs. A single run can contain a name, breaks and contacts."""
    line = 1
    for run in list(elements(paragraph, WORD, "r")):
        props = _properties(run, "rPr")
        current = run
        start = line
        # Clone from unstyled properties each time, so heading bold does not leak
        # into contact lines after a break in the same Word run.
        original = props.cloneNode(True)
        for node in list(run.childNodes):
            if node is props:
                continue
            if start != line:
                following = run.cloneNode(False)
                following.appendChild(original.cloneNode(True))
                run.parentNode.insertBefore(following, current.nextSibling)
                yield start, current
                current, start = following, line
            if current is not run:
                current.appendChild(node)
            if node.namespaceURI == WORD and node.localName in ("br", "cr"):
                line += 1
        yield start, current


def _paragraph(doc, paragraph, role, lines, *, join_next=False):
    before, after = PALETTE[role][-2:]
    props = _properties(paragraph, "pPr")
    heading = role in ("title", "section", "position")
    changes = {"spacing":_element(doc,"spacing",before=before,after=after,line=264,lineRule="auto")}
    if heading or join_next:
        changes.update(keepNext=_element(doc,"keepNext"), keepLines=_element(doc,"keepLines"))
    if role == "profile":
        changes["keepLines"] = _element(doc,"keepLines")
    if role == "section":
        border = _element(doc,"pBdr")
        border.appendChild(_element(doc,"bottom",val="single",sz=5,space=3,color="A1C7C2"))
        changes.update(pBdr=border, outlineLvl=_element(doc,"outlineLvl",val=0))
    _set(props, changes, "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr "
         "suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct "
         "topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind "
         "contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment "
         "textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange")
    _style(doc, _properties(props,"rPr"), role)
    for line, run in _line_runs(paragraph):
        _style(doc, _properties(run,"rPr"), lines.get(line, "body" if lines else role))


def _insert_profile(doc, paragraphs, roles, profile, values):
    require(isinstance(profile,dict) and set(profile)=={"text","sources"})
    text, refs = profile["text"], profile["sources"]
    if text == "" and refs == []:
        return 0
    require(isinstance(text,str) and text.strip() and len(text)<=280 and not CONTROL.search(text)
            and all(c not in text.lower() for c in ("\n","\t","@","://","www.","mailto:","<",">")))
    require(isinstance(refs,list) and 1<=len(refs)<=8
            and all(isinstance(k,str) and values.get(k,"").strip() for k in refs)
            and len(set(refs))==len(refs))
    title = next(k for k,role in roles.items() if role=="title")
    index = int(title.split(".")[0])
    require(index == int(next(k for k,v in values.items() if v.strip()).split(".")[0]))
    anchor = paragraphs[index-1]
    parent = anchor.parentNode
    require(parent.namespaceURI==WORD and parent.localName=="body" and not elements(anchor,WORD,"sectPr"))
    paragraph = _element(doc,"p")
    run = paragraph.appendChild(_element(doc,"r"))
    run.appendChild(_element(doc,"t")).appendChild(doc.createTextNode(text))
    _paragraph(doc, paragraph, "profile", {1:"profile"})
    parent.insertBefore(paragraph, anchor.nextSibling)
    return index+1


def design(source, changes, layout, profile=None):
    require(source.ext == "docx" and isinstance(layout,list) and 1 <= len(layout) <= 200)
    roles = {}
    for item in layout:
        require(isinstance(item,dict) and set(item)=={"id","role"} and item["role"] in ROLES)
        key = item["id"]
        require(isinstance(key,str) and source.values.get(key,"").strip())
        require(key not in roles)
        roles[key] = item["role"]
    require(list(roles.values()).count("title")==1)
    original = source.values
    if changes != []:
        (_, raw), _ = source.edited(changes)
        source = Document("docx",raw)
    doc = source.trees["word/document.xml"]
    doc.documentElement.setAttribute("xmlns:w", WORD)
    paragraphs = elements(doc,WORD,"p")
    require(len(paragraphs)<=1500)
    require(all(source.values[key].strip() for key in roles))
    by_paragraph = {}
    for key, text in source.values.items():
        if text.strip():
            index, _, line = key.partition(".")
            by_paragraph.setdefault(int(index), {})[int(line or 1)] = key
    assigned = dict(roles)
    styles = {}
    for i, paragraph in enumerate(paragraphs,1):
        keys = by_paragraph.get(i,{})
        first = next(iter(keys.values()), None)
        role = roles.get(first, "body" if first else "blank")
        if role in ("title","position"):
            for key in keys.values():
                assigned.setdefault(key,"detail")
        lines = {n:assigned.get(key,"body") for n,key in keys.items()}
        styles[i] = (role,lines)
    # Keep short job descriptions together instead of stranding the last
    # bullet on the next page. Long descriptions can flow normally.
    join_next = set()
    for i,(role,_) in styles.items():
        if role != "position":
            continue
        end = i+1
        while end in styles and styles[end][0] in ("body","detail") and end <= i+4:
            end += 1
        if 2 <= end-i-1 <= 3 and sum(len(source.values[k]) for n in range(i+1,end)
                                      for k in by_paragraph[n].values()) <= 450:
            join_next.update(range(i+1,end-1))
    for i, paragraph in enumerate(paragraphs,1):
        _paragraph(doc,paragraph,*styles[i],join_next=i in join_next)
    added = _insert_profile(doc, paragraphs, roles, profile, original) if profile is not None else 0
    parts = dict(source.parts)
    parts["word/document.xml"] = doc.toxml(encoding="utf-8")
    raw = archive(parts)
    reopened = Document("docx",raw)
    # Keep the original identifiers for comparison. Only the inserted row is extra.
    def saved_key(key):
        index, dot, line = key.partition(".")
        return str(int(index)+1)+dot+line if added and int(index)>=added else key
    expected = {saved_key(k):v for k,v in source.values.items()}
    if added:
        expected[str(added)] = profile["text"]
    require(reopened.values == expected)
    saved = elements(reopened.trees["word/document.xml"],WORD,"p")
    require(len(saved)==len(paragraphs)+bool(added))
    styles = {saved_key(k):role for k,role in assigned.items()}
    if added:
        styles[str(added)] = "profile"
    for key, role in styles.items():
        _, size, colour, _, _ = PALETTE[role]
        for node in reopened.locations[key]:
            run = node.parentNode
            require(run.namespaceURI == WORD and run.localName == "r")
            for tag, val in (("sz",str(size)), ("color",colour)):
                props = elements(run,WORD,tag)
                require(len(props)==1 and props[0].getAttributeNS(WORD,"val")==val)
    result = dict(reopened.payload(), layout=assigned)
    if added:
        result["values"] = {k:reopened.values[saved_key(k)] for k in source.values}
        result["profile"] = dict(text=reopened.values[str(added)],sources=profile["sources"])
    return ("upraveno.docx",raw), result
