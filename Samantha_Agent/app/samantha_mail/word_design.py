"""A bounded DOCX redesign. The model picks roles, never XML, fonts or paths."""
from .office import Document, WORD, archive, elements, require

# Font, size in half-points, colour, space before/after in twips.
PALETTE = {
    "title": ("Cambria", 48, "173552", 0, 60),
    "subtitle": ("Calibri", 26, "09685F", 0, 80),
    "section": ("Calibri", 26, "11685E", 180, 90),
    "position": ("Calibri", 23, "173552", 100, 40),
    "detail": ("Calibri", 20, "41576B", 0, 55),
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


def _paragraph(doc, paragraph, role):
    font, size, colour, before, after = PALETTE[role]
    props = _properties(paragraph, "pPr")
    heading = role in ("title", "section", "position")
    changes = {"spacing":_element(doc,"spacing",before=before,after=after,line=264,lineRule="auto")}
    if heading:
        changes.update(keepNext=_element(doc,"keepNext"), keepLines=_element(doc,"keepLines"))
    if role == "section":
        border = _element(doc,"pBdr")
        border.appendChild(_element(doc,"bottom",val="single",sz=5,space=3,color="A1C7C2"))
        changes.update(pBdr=border, outlineLvl=_element(doc,"outlineLvl",val=0))
    _set(props, changes, "pStyle keepNext keepLines pageBreakBefore framePr widowControl numPr "
         "suppressLineNumbers pBdr shd tabs suppressAutoHyphens kinsoku wordWrap overflowPunct "
         "topLinePunct autoSpaceDE autoSpaceDN bidi adjustRightInd snapToGrid spacing ind "
         "contextualSpacing mirrorIndents suppressOverlap jc textDirection textAlignment "
         "textboxTightWrap outlineLvl divId cnfStyle rPr sectPr pPrChange")
    targets = [_properties(r,"rPr") for r in elements(paragraph,WORD,"r")]
    targets.append(_properties(props,"rPr"))
    for style in targets:
        changes = {"rFonts":_element(doc,"rFonts",ascii=font,hAnsi=font,cs=font),
                   "sz":_element(doc,"sz",val=size), "szCs":_element(doc,"szCs",val=size),
                   "color":_element(doc,"color",val=colour)}
        if heading:
            changes["b"] = _element(doc,"b")
        _set(style,changes,"rStyle rFonts b bCs i iCs caps smallCaps strike dstrike outline shadow "
             "emboss imprint noProof snapToGrid vanish webHidden color spacing w kern position sz szCs "
             "highlight u effect bdr shd fitText vertAlign rtl cs em lang eastAsianLayout specVanish "
             "oMath rPrChange")


def design(source, changes, layout):
    require(source.ext == "docx" and isinstance(layout,list) and 1 <= len(layout) <= 200)
    roles = {}
    for item in layout:
        require(isinstance(item,dict) and set(item)=={"id","role"} and item["role"] in ROLES)
        key = item["id"]
        require(isinstance(key,str) and source.values.get(key,"").strip())
        index = int(key.split(".")[0])
        require(index not in roles)
        roles[index] = item["role"]
    require(list(roles.values()).count("title")==1)
    if changes != []:
        (_, raw), _ = source.edited(changes)
        source = Document("docx",raw)
    doc = source.trees["word/document.xml"]
    doc.documentElement.setAttribute("xmlns:w", WORD)
    paragraphs = elements(doc,WORD,"p")
    require(len(paragraphs)<=1500)
    nonempty = {int(k.split(".")[0]) for k,v in source.values.items() if v.strip()}
    require(roles.keys() <= nonempty)
    assigned = {}
    for i, paragraph in enumerate(paragraphs,1):
        role = roles.get(i,"body" if i in nonempty else "blank")
        _paragraph(doc,paragraph,role)
        if i in roles:
            assigned[str(i)] = role
    parts = dict(source.parts)
    parts["word/document.xml"] = doc.toxml(encoding="utf-8")
    raw = archive(parts)
    reopened = Document("docx",raw)
    require(reopened.values == source.values)
    saved = elements(reopened.trees["word/document.xml"],WORD,"p")
    require(len(saved)==len(paragraphs))
    for index, role in roles.items():
        p = saved[index-1]
        _, size, colour, _, _ = PALETTE[role]
        for tag, val in (("sz",str(size)), ("color",colour)):
            props = elements(p,WORD,tag)
            require(props and all(v.getAttributeNS(WORD,"val")==val for v in props))
    return ("upraveno.docx",raw), dict(reopened.payload(),layout=assigned)
