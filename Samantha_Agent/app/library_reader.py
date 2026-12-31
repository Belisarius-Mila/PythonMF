"""Private, script-free reading views. Never serve a downloaded page as Cockpit HTML."""

from __future__ import annotations

import base64
import binascii
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser
from itertools import groupby
from pathlib import Path
import plistlib
import re
from urllib.parse import urljoin, urlsplit, urlencode

from app import article_archive as archive
from app.library_images import prepare_library_photo

MAX_SOURCE = 7 * 1024 * 1024
MAX_PICTURES = 16
MAX_TEXT = 500_000
READER_MARK = '<!doctype html><meta charset="utf-8"><meta name="library-reader" content="1">'
BLOCK_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "blockquote", "li", "figcaption", "pre"}
BOUNDARY = BLOCK_TAGS | {
    "article",
    "main",
    "section",
    "header",
    "div",
    "figure",
    "br",
    "ul",
    "ol",
    "tr",
    "td",
}
IGNORE = {
    "script",
    "noscript",
    "style",
    "svg",
    "iframe",
    "template",
    "object",
    "form",
    "nav",
    "aside",
    "footer",
    "head",
}
VOID = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}


def web_url(value: str, base: str = "") -> str:
    """Only explicit web destinations. No active content, credentials, or network I/O."""
    value = str(value or "").strip()
    if not value or len(value) > 8192 or "\\" in value or any(ord(c) < 32 for c in value):
        return ""
    try:
        if value.startswith("safari-reader://") and base:
            # Safari rewrites same-site paths when copying from Reader.
            if urlsplit(value).netloc != urlsplit(base).netloc:
                return ""
            value = urlsplit(base).scheme + value[len("safari-reader") :]
        url = urljoin(base, value) if base else value
        parts = urlsplit(url)
        if (
            parts.scheme in ("http", "https")
            and parts.hostname
            and parts.username is None
            and parts.port != 0
        ):
            return url if not any(c.isspace() for c in parts.netloc) else ""
    except ValueError:
        pass
    return ""


def _words(text):
    return " ".join(text.split())


INLINE = {"b": "strong", "strong": "strong", "i": "em", "em": "em", "sup": "sup", "sub": "sub"}


@dataclass(frozen=True)
class Span:
    text: str
    link: str = ""
    emphasis: tuple[str, ...] = ()

    def render(self):
        label = escape(self.text)
        for kind in self.emphasis:
            label = f"<{kind}>{label}</{kind}>"
        return label


@dataclass(frozen=True)
class Block:
    kind: str
    text: str
    spans: tuple[Span, ...] = ()
    image: str = ""

    def render(self):
        if self.kind == "img":
            return f'<img src="{escape(self.image)}" alt="{escape(self.text)}">'
        parts = []
        for link, group in groupby(self.spans, key=lambda span: span.link):
            safe = web_url(link)
            label = "".join(span.render() for span in group)
            parts.append(
                f'<a href="{escape(safe)}" rel="noopener noreferrer" target="_blank">{label}</a>'
                if safe
                else label
            )
        content = "".join(parts) or escape(self.text)
        tag = self.kind if self.kind in BLOCK_TAGS else "p"
        return f"<{tag}>{content}</{tag}>"


class Blocks(HTMLParser):
    """Extract passive blocks in order. Never execute, inject or fetch the input."""

    def __init__(self, url, *, resources=None, images=False, scope="", match_class=""):
        super().__init__(convert_charrefs=True)
        self.url = url
        self.resources = resources or {}
        self.images = images
        self.scope = scope
        self.match_class = match_class
        self.depth = 0
        self.closed = False
        self.ignore = []
        self.kind = "p"
        self.href = ""
        self.emphasis = Counter()
        self.spans = []
        self.blocks = []
        self.missing = 0
        self.seen = 0
        self.picture_bytes = 0

    def flush(self):
        text = "".join(span.text for span in self.spans).strip()
        if text:
            self.blocks.append(Block(self.kind, text, tuple(self.spans)))
        self.spans = []
        self.kind = "p"
        if len(self.blocks) > 12000:
            raise ValueError("Článek obsahuje příliš mnoho částí.")

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if self.closed:
            return
        if self.ignore:
            if tag == self.ignore[-1]:
                self.ignore.append(tag)
            return
        if (
            tag in IGNORE
            or "hidden" in attrs
            or attrs.get("aria-hidden") == "true"
            or any(
                c in classes
                for c in ("lightbox__source", "lightbox__close", "lightbox__zoom", "content-box-wrap")
            )
        ):
            if tag not in VOID:
                self.ignore.append(tag)
            return
        if self.scope:
            if tag == self.scope and (self.depth or not self.match_class or self.match_class in classes):
                self.depth += 1
            if not self.depth:
                return
        if tag in BOUNDARY:
            self.flush()
            if tag in BLOCK_TAGS:
                self.kind = tag
        elif tag in INLINE:
            self.emphasis[INLINE[tag]] += 1
        elif tag == "a":
            if self.spans and self.spans[-1].link and not self.spans[-1].text.endswith(" "):
                self.spans.append(Span(" "))
            self.href = web_url(attrs.get("href"), self.url)
        elif tag == "img" and self.images:
            self.picture(attrs)

    def handle_endtag(self, tag):
        if self.ignore:
            if tag == self.ignore[-1]:
                self.ignore.pop()
            return
        if self.closed or self.scope and not self.depth:
            return
        if tag == "a":
            self.href = ""
        if tag in INLINE and self.emphasis[INLINE[tag]]:
            self.emphasis[INLINE[tag]] -= 1
        if tag in BOUNDARY:
            self.flush()
        if tag == self.scope and self.depth:
            self.depth -= 1
            self.closed = not self.depth

    def handle_data(self, data):
        if self.closed or self.ignore or self.scope and not self.depth:
            return
        if data:
            active = tuple(sorted(k for k, count in self.emphasis.items() if count))
            self.spans.append(Span(re.sub(r"\s+", " ", data), self.href, active))
            if len(self.spans) > 12000:
                raise ValueError("Příliš složité formátování. Zkus vložit prostý text.")

    def picture(self, attrs):
        src = attrs.get("src") or ""
        self.seen += 1
        if self.seen > MAX_PICTURES:
            self.missing += 1
            return
        alt = _words(attrs.get("alt") or "")[:500]
        try:
            raw = self.resources.get(web_url(src, self.url))
            if src.lower().startswith("data:image/") and ";base64," in src[:100]:
                raw = base64.b64decode(src.split(",", 1)[1], validate=True)
            if not raw:
                raise ValueError()
            jpeg = prepare_library_photo(raw)
            self.picture_bytes += len(jpeg)
            if self.picture_bytes > 3 * 1024 * 1024:
                raise ValueError()
        except (binascii.Error, ValueError, OSError, TypeError):
            self.missing += 1
            if alt:
                self.flush()
                self.blocks.append(Block("figcaption", alt))
            return
        self.flush()
        image = "data:image/jpeg;base64," + base64.b64encode(jpeg).decode("ascii")
        self.blocks.append(Block("img", alt, image=image))

    def parse(self, source):
        try:
            self.feed(source)
            self.close()
        except (AssertionError, RecursionError) as exc:
            raise ValueError("Poškozené HTML. Zkus vložit samotný text.") from exc
        self.flush()
        return self.blocks


def _webarchive(blob, url):
    # Safari stores resources locally. Never follow references out of a saved file.
    try:
        payload = base64.b64decode(blob, validate=True)
        if len(payload) > MAX_SOURCE or not payload.startswith(b"bplist00"):
            raise ValueError()
        saved = plistlib.loads(payload, fmt=plistlib.FMT_BINARY)
        main = saved["WebMainResource"]
        html = main["WebResourceData"]
        origin = main["WebResourceURL"]
        if not isinstance(html, bytes) or not isinstance(origin, str):
            raise ValueError()
        origin = web_url(origin, url if origin.startswith("safari-reader://") else "")
        images = {}
        resources = saved.get("WebSubresources", [])
        if not isinstance(resources, list) or len(resources) > 4000:
            raise ValueError()
        for obj in resources:
            if not str(obj.get("WebResourceMIMEType", "")).startswith("image/"):
                continue
            key = web_url(obj.get("WebResourceURL"), origin)
            data = obj.get("WebResourceData")
            if key and isinstance(data, bytes):
                images[key] = data
    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        IndexError,
        OverflowError,
        RecursionError,
        plistlib.InvalidFileException,
    ) as exc:
        raise ValueError("Safari archiv nelze přečíst. Zkopíruj text přímo ze Čtečky.") from exc
    if not origin or (url and urlsplit(origin)[:4] != urlsplit(url)[:4]):
        raise ValueError("Archiv patří jiné adrese. Ověř původní URL článku.")
    return archive.decode_html_document(html), images, url or origin


def _render_blocks(blocks):
    parts = []
    in_list = False
    for block in blocks:
        if in_list != (block.kind == "li"):
            parts.append("</ul>" if in_list else "<ul>")
            in_list = not in_list
        parts.append(block.render())
    if in_list:
        parts.append("</ul>")
    return "\n".join(parts)


def _article_text(blocks):
    return "\n".join(b.text for b in blocks if b.kind != "img")


def _national_geographic(source, url, resources):
    """Safari saves the publisher page under Reader. Isolate its lead and actual body."""
    header = Blocks(url, scope="h1").parse(source)
    lead = Blocks(url, scope="p", match_class="js-article-perex").parse(source)
    cover = Blocks(url, resources=resources, images=True, scope="div", match_class="js-article-image")
    cover_blocks = cover.parse(source)
    body = Blocks(url, resources=resources, images=True, scope="section", match_class="article-body")
    blocks = body.parse(source)
    if not header or not any(b.kind == "p" and len(b.text) > 80 for b in blocks):
        raise ValueError("Chybí tělo článku. Zkopíruj přímo text ze Čtečky Safari.")
    return [*header, *lead, *cover_blocks, *blocks], body.missing + cover.missing


def prepare(url, *, markup="", plain="", title="", webarchive="", saved=False):
    """Return a reviewable inert snapshot. It carries no original scripts or remote images."""
    if url and not web_url(url):
        raise ValueError("Zadej úplnou adresu článku včetně https://.")
    url = web_url(url)
    resources = {}
    use_file_body = bool(webarchive and not markup and not plain.strip())
    if webarchive:
        file_body, resources, url = _webarchive(webarchive, url)
        if use_file_body:
            markup = file_body
    if not url:
        raise ValueError("Zadej úplnou adresu článku včetně https://.")
    if len(markup.encode()) > MAX_SOURCE or len(plain) > MAX_TEXT:
        raise ValueError("Článek je příliš velký. Vlož jen jeho text a fotografie přidej zvlášť.")
    if not markup and plain.strip():
        markup = "".join(f"<p>{escape(line)}</p>" for line in plain.splitlines())
    if not markup.strip():
        raise ValueError("Vlož článek ze Čtečky Safari.")
    if saved and not markup.startswith(READER_MARK):
        raise ValueError("Znovu připrav náhled článku.")
    if re.search(
        r"cf-chl-|challenge-platform|<title>\s*(just a moment|access denied|403 forbidden)", markup, re.I
    ):
        raise ValueError("Web vrátil ověřovací stránku. Zkopíruj přímo otevřený článek ze Čtečky Safari.")
    scope = (
        "article"
        if re.search(r"<article\b", markup, re.I)
        else "main"
        if re.search(r"<main\b", markup, re.I)
        else ""
    )
    if use_file_body and not scope:
        raise ValueError("V archivu chybí samostatný článek. Vlož přímo obsah Čtečky.")
    if (
        use_file_body
        and urlsplit(url).hostname in {"nationalgeographic.cz", "www.nationalgeographic.cz"}
        and "article-body" in markup
    ):
        blocks, missing = _national_geographic(markup, url, resources)
    else:
        parser = Blocks(url, images=True, resources=resources, scope=scope)
        blocks = parser.parse(markup)
        missing = parser.missing
    if not saved:
        # A long photographic description frequently exists only as alt text.
        with_captions = []
        for index, block in enumerate(blocks):
            with_captions.append(block)
            if block.kind != "img" or len(block.text) < 40:
                continue
            following = blocks[index + 1] if index + 1 < len(blocks) else None
            if not following or (following.kind != "figcaption" and _words(following.text) != block.text):
                with_captions.append(Block("figcaption", block.text))
        blocks = with_captions
    heading = next((x for x in blocks if x.kind == "h1"), None)
    title = _words(title or (heading.text if heading else "") or archive.extract_title(markup))
    if not saved and heading and _words(heading.text) == title:
        blocks.remove(heading)
    if not title:
        first = next((x.text for x in blocks if x.kind != "img"), "")
        title = first[:120] or urlsplit(url).hostname
    title = title[:500]
    text = _article_text(blocks)
    if (
        len(text) < 40
        or len(text) > MAX_TEXT
        or re.match(r"^(just a moment|access denied|403 forbidden|ověřte, že jste člověk)", text, re.I)
    ):
        raise ValueError("Chybí čitelný text článku. Vyber v Safari celý článek, ne jen nadpis.")
    if len(blocks) > 4000:
        raise ValueError("Článek má příliš mnoho částí.")
    clean = (
        READER_MARK
        + "<title>"
        + escape(title)
        + "</title><article>\n"
        + _render_blocks(blocks)
        + "\n</article>"
    )
    if len(clean.encode()) > MAX_SOURCE:
        raise ValueError("Článek překračuje velikost náhledu.")
    return dict(
        ok=True,
        title=title,
        url=url,
        markup=clean,
        text=text,
        images=sum(b.kind == "img" for b in blocks),
        missing=missing,
        links=clean.count("<a href="),
    )


def save(url, markup, title, category, tags, *, archive_root=archive.DEFAULT_ARCHIVE_ROOT):
    # A client can change any preview field. Parse and validate the snapshot again.
    if archive.normalize_category(category) == "books":
        raise ValueError("Pro webový článek vyber jinou kategorii než knihy.")
    draft = prepare(url, markup=markup, title=title, saved=True)
    if draft["missing"]:
        raise ValueError("Obrázky se nepodařilo ověřit. Znovu připrav náhled.")
    metadata = archive.write_article_archive(
        source_url=draft["url"],
        html_bytes=draft["markup"].encode(),
        article=archive.ExtractedArticle(draft["title"], draft["text"], draft["url"]),
        archive_root=archive_root,
        now=datetime.now(timezone.utc).replace(microsecond=0),
        category=category,
        tags=tags,
        reader=True,
    )
    return dict(
        ok=True,
        message="Článek ze Čtečky je v Knihovně.",
        item=archive.article_item_from_raw(metadata).to_summary(),
    )


def matching_blocks(item, text, root):
    """The editable text is authoritative. A historical page is never a replacement for it."""
    path = archive.resolve_archive_relative_file(root, item.html_file)
    blocks = []
    snapshot = False
    if path and path.is_file() and path.stat().st_size <= MAX_SOURCE:
        try:
            raw = path.read_bytes()
            snapshot = raw.startswith(READER_MARK.encode())
            source = archive.decode_html_document(raw if snapshot else archive.decompress_http_body(raw))
            parser = Blocks(
                item.source_url or item.canonical_url, images=snapshot, scope="article" if snapshot else ""
            )
            blocks = parser.parse(source)
        except (ValueError, UnicodeError, AssertionError, RecursionError, OSError):
            blocks = []
    if snapshot and text.strip() == _article_text(blocks):
        return blocks
    counts = Counter(b.text for b in blocks)
    by_text = {b.text: b for b in blocks if b.kind != "img" and counts[b.text] == 1}
    current = [line for line in text.splitlines() if line.strip()]
    # Keep inline photos with a surviving caption/paragraph after a text edit.
    before = {}
    pending = []
    if snapshot:
        remaining = set(current)
        for block in blocks:
            if block.kind == "img":
                pending.append(block)
            elif pending and block.text in by_text and block.text in remaining:
                before[block.text] = pending
                pending = []
    result = []
    for line in current:
        result.extend(before.pop(line, ()))
        result.append(by_text.get(line, Block("p", line)))
    result.extend(pending)
    return result


def page(article_id, *, archive_root=archive.DEFAULT_ARCHIVE_ROOT):
    item = archive.find_article(article_id, archive_root=archive_root)
    if not item or item.source_type != "url" or item.category == "books":
        return None
    path = archive.resolve_archive_relative_file(archive_root, item.text_file)
    if not path or not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace").strip()
    blocks = matching_blocks(item, text, archive_root)
    title = item.title
    if blocks and blocks[0].kind != "img" and _words(blocks[0].text) == _words(title):
        blocks = blocks[1:]
    address = web_url(item.source_url) or web_url(item.canonical_url)
    source = (
        f'<a href="{escape(address)}" target="_blank" rel="noopener noreferrer">Otevřít na webu ↗</a>'
        if address
        else ""
    )
    photos = []
    for attachment in item.attachments:
        if attachment.kind != "image":
            continue
        params = urlencode({"id": item.id, "attachment_id": attachment.id, "variant": "readable"})
        photos.append(
            f'<figure><img alt="{escape(attachment.label)}" src="/api/library/attachment?{escape(params)}"><figcaption>{escape(attachment.label)}</figcaption></figure>'
        )
    css = (
        Path(__file__)
        .with_name("frontend")
        .joinpath("cockpit", "library_reader.css")
        .read_text(encoding="utf-8")
    )
    return f"""<!doctype html><html lang="cs"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{escape(title)}</title><style>{css}</style></head>
<body><main><nav aria-label="Nastavení čtení">
<label><input type="checkbox" id="large"> Větší písmo</label>
<label><input type="checkbox" id="sans"> Bezpatkové</label>
<label><input type="checkbox" id="dark"> Tmavé pozadí</label>
</nav><article><header><p class="section">Knihovna &ensp; / &ensp; {escape(item.category_label)}</p>
<h1>{escape(title)}</h1></header>
{_render_blocks(blocks)}
{"".join(photos)}</article><footer>{source}</footer></main></body></html>"""
