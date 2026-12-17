"""Render ``encyclopedia/mediawiki/import.xml`` as static MediaWiki-style HTML.

Offline and dependency-free: a local preview of the pages ``build_mediawiki``
exports, for review before (or instead of) importing them into a live wiki.
The preview reads the import file itself, so what it shows is exactly what
``Special:Import`` would load.

Output: ``<workdir>/encyclopedia/mediawiki/preview/``

- ``index.html`` — list of term pages and categories.
- one ``.html`` per page (redirects become a short "redirect to" page).

Only the wikitext subset that ``mediawiki_export`` writes is supported:
``== headings ==``, ``* bullets``, ``'''bold'''``, ``''italic''``,
``[url label]``, ``[[Page]]``/``[[Page|label]]``, ``[[Category:X]]``,
``#REDIRECT [[X]]`` and ``<nowiki>``.

Usage::

    python -m semantic_corpus.cluster_review.mediawiki_preview <workdir>
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

from semantic_corpus.cluster_review.mediawiki_export import (
    CATEGORY_NS,
    MEDIAWIKI_EXPORT_NS,
    _file_stem,
)

_NS = {"mw": MEDIAWIKI_EXPORT_NS}

_UI: Dict[str, Dict[str, Any]] = {
    "en": {
        "tabs": ["Page", "Discussion", "Read", "Edit", "History"],
        "origin": "Source",
        "categories": "Categories",
        "redirect": "Redirect to",
        "index": "Pages",
        "category_pages": "Pages in category",
        "terms": "Terms",
        "cats": "Categories",
    },
    "es": {
        "tabs": ["Página", "Discusión", "Leer", "Editar", "Historial"],
        "origin": "Origen",
        "categories": "Categorías",
        "redirect": "Redirección a",
        "index": "Páginas",
        "category_pages": "Páginas en la categoría",
        "terms": "Términos",
        "cats": "Categorías",
    },
    "pt": {
        "tabs": ["Página", "Discussão", "Ler", "Editar", "Histórico"],
        "origin": "Origem",
        "categories": "Categorias",
        "redirect": "Redirecionamento para",
        "index": "Páginas",
        "category_pages": "Páginas na categoria",
        "terms": "Termos",
        "cats": "Categorias",
    },
}

_CSS = """
body{margin:0;background:#fff;font-family:Arial,Helvetica,sans-serif;color:#202122}
.top{display:flex;align-items:center;gap:14px;padding:14px 28px;
 border-bottom:1px solid #a2a9b1;font-size:15px;color:#54595d}
.top b{color:#202122;font-size:18px}.top a{color:#54595d;text-decoration:none}
.tabs{display:flex;gap:22px;padding:0 28px;font-size:15px;border-bottom:1px solid #a2a9b1}
.tabs span{padding:10px 0;color:#36c}
.tabs span.on{color:#202122;border-bottom:2px solid #202122}
main{padding:10px 28px 22px;max-width:1100px}
h1{font-family:'Linux Libertine',Georgia,Times,serif;font-weight:400;font-size:34px;
 margin:12px 0 4px;border-bottom:1px solid #a2a9b1;padding-bottom:4px}
.from{font-size:14px;color:#54595d;margin-bottom:10px}
h2{font-family:'Linux Libertine',Georgia,Times,serif;font-weight:400;font-size:25px;
 border-bottom:1px solid #a2a9b1;margin:18px 0 8px;padding-bottom:2px}
p,li{font-size:17px;line-height:1.5}
ul{margin:4px 0 4px 22px;padding:0}
a{color:#36c}a.ext{color:#36c}
.cats{margin-top:18px;border:1px solid #a2a9b1;background:#f8f9fa;padding:8px 12px;font-size:15px}
.cats a{margin-left:6px}
.redirect{font-size:17px}
"""

_LINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]*))?\]\]")
_EXT_RE = re.compile(r"\[(https?://[^\s\]]+)(?:\s+([^\]]*))?\]")
_NOWIKI_RE = re.compile(r"<nowiki>(.*?)</nowiki>", re.S)
_REDIRECT_RE = re.compile(r"^#REDIRECT\s*\[\[([^\]|]+)", re.I)


def _ui(lang: str) -> Dict[str, Any]:
    return _UI.get((lang or "en").split("-")[0].lower(), _UI["en"])


def page_href(title: str) -> str:
    """Relative URL of a page's preview file."""
    return quote(_file_stem(title) + ".html")


def _is_category(title: str) -> bool:
    return title.startswith(CATEGORY_NS + ":")


def _inline(text: str) -> str:
    """Wikitext inline markup → HTML (input is raw wikitext, output is safe HTML)."""
    stash: List[str] = []

    def keep(fragment: str) -> str:
        stash.append(fragment)
        return f"\x00{len(stash) - 1}\x00"

    # <nowiki> content is literal: escape it and hide it from later passes.
    text = _NOWIKI_RE.sub(lambda m: keep(html.escape(m.group(1))), text)

    def ext(m: re.Match) -> str:
        url, label = m.group(1), m.group(2) or m.group(1)
        return keep(
            f'<a class="ext" href="{html.escape(url, quote=True)}">'
            f"{_inline_simple(label)}</a>"
        )

    text = _EXT_RE.sub(ext, text)

    def internal(m: re.Match) -> str:
        target, label = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        return keep(f'<a href="{page_href(target)}">{html.escape(label)}</a>')

    text = _LINK_RE.sub(internal, text)
    text = _inline_simple(text)
    # Stashed fragments can hold other placeholders (a <nowiki> label inside
    # an external link), so resolve until none are left.
    while "\x00" in text:
        text = re.sub("\x00(\\d+)\x00", lambda m: stash[int(m.group(1))], text)
    return text


def _inline_simple(text: str) -> str:
    """Escape, then bold/italic (the stash placeholders survive escaping)."""
    text = html.escape(text, quote=False)
    text = re.sub(r"'''(.+?)'''", r"<b>\1</b>", text)
    text = re.sub(r"''(.+?)''", r"<i>\1</i>", text)
    return text


def render_wikitext(text: str) -> Tuple[str, List[str]]:
    """Return (body HTML, category names) for one page's wikitext."""
    categories: List[str] = []
    out: List[str] = []
    in_list = False
    paragraph: List[str] = []

    def flush_paragraph() -> None:
        if paragraph:
            out.append("<p>" + " ".join(_inline(p) for p in paragraph) + "</p>")
            paragraph.clear()

    def close_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in text.splitlines():
        line = raw.rstrip()
        cat = re.fullmatch(r"\[\[" + CATEGORY_NS + r":([^\]|]+)(?:\|[^\]]*)?\]\]", line)
        if cat:
            categories.append(cat.group(1).strip())
            continue
        if not line.strip():
            flush_paragraph()
            close_list()
            continue
        heading = re.fullmatch(r"(={2,6})\s*(.*?)\s*\1", line)
        if heading:
            flush_paragraph()
            close_list()
            level = len(heading.group(1))
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            continue
        if line.startswith("*"):
            flush_paragraph()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{_inline(line.lstrip('*').strip())}</li>")
            continue
        close_list()
        paragraph.append(line)

    flush_paragraph()
    close_list()
    return "\n".join(out), categories


def _origin(workdir: Path) -> Optional[str]:
    """Repository name(s) the corpus came from, if recorded."""
    for name in ("query.json", "corpus.json"):
        try:
            data = json.loads((workdir / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict):
            continue
        repo = data.get("repository") or data.get("repositories")
        if isinstance(repo, list):
            repo = ", ".join(str(r) for r in repo if r)
        if repo:
            return str(repo)
    return None


def _document(
    *,
    title: str,
    body: str,
    lang: str,
    origin: Optional[str],
    categories: List[str],
    page_title: Optional[str] = None,
) -> str:
    ui = _ui(lang)
    tabs = "".join(
        f'<span class="{"on" if i == 0 else ""}">{html.escape(t)}</span>'
        for i, t in enumerate(ui["tabs"])
    )
    source = "semantic_corpus" + (f" · {origin}" if origin else "")
    cats = ""
    if categories:
        links = " |".join(
            f'<a href="{page_href(CATEGORY_NS + ":" + c)}">{html.escape(c)}</a>'
            for c in categories
        )
        cats = f'<div class="cats"><b>{html.escape(ui["categories"])}:</b>{links}</div>'
    return (
        "<!doctype html>\n"
        f'<html lang="{html.escape(lang)}"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{html.escape(page_title or title)}</title><style>{_CSS}</style>"
        "</head><body>"
        '<div class="top"><b>MediaWiki preview</b>'
        "<span>· page generated by semantic_corpus (import.xml)</span>"
        f'<a href="index.html">{html.escape(ui["index"])}</a></div>'
        f'<div class="tabs">{tabs}</div><main>'
        f"<h1>{html.escape(title)}</h1>"
        f'<div class="from">{html.escape(ui["origin"])}: {html.escape(source)}</div>'
        f"{body}{cats}</main></body></html>\n"
    )


def read_import_xml(xml_path: Path) -> Tuple[str, List[Dict[str, Any]]]:
    """Return (lang, pages) from a MediaWiki export-0.11 file."""
    root = ET.parse(xml_path).getroot()
    lang = root.get("{http://www.w3.org/XML/1998/namespace}lang") or "en"
    pages = []
    for page in root.findall("mw:page", _NS):
        redirect = page.find("mw:redirect", _NS)
        pages.append(
            {
                "title": page.findtext("mw:title", default="", namespaces=_NS),
                "ns": int(page.findtext("mw:ns", default="0", namespaces=_NS)),
                "redirect": redirect.get("title") if redirect is not None else None,
                "text": page.findtext(
                    "mw:revision/mw:text", default="", namespaces=_NS
                ),
            }
        )
    return lang, pages


def build_preview(workdir: Path, *, xml_path: Optional[Path] = None) -> Dict[str, Any]:
    """Write ``encyclopedia/mediawiki/preview/`` from ``import.xml``."""
    workdir = Path(workdir)
    mw_dir = workdir / "encyclopedia" / "mediawiki"
    xml_path = Path(xml_path) if xml_path else mw_dir / "import.xml"
    if not xml_path.is_file():
        from semantic_corpus.core.exceptions import CorpusError

        raise CorpusError(f"Missing {xml_path}; run the mediawiki step first")

    lang, pages = read_import_xml(xml_path)
    ui = _ui(lang)
    origin = _origin(workdir)
    out_dir = mw_dir / "preview"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.html"):
        old.unlink()

    members: Dict[str, List[str]] = {}
    rendered: Dict[str, Tuple[str, List[str]]] = {}
    for page in pages:
        if page["redirect"] or _is_category(page["title"]):
            continue
        body, cats = render_wikitext(page["text"])
        rendered[page["title"]] = (body, cats)
        for cat in cats:
            members.setdefault(cat, []).append(page["title"])

    counts = {"pages": 0, "redirects": 0, "categories": 0}
    for page in pages:
        title = page["title"]
        if page["redirect"]:
            target = page["redirect"]
            body = (
                f'<p class="redirect">{html.escape(ui["redirect"])}: '
                f'<a href="{page_href(target)}">{html.escape(target)}</a></p>'
            )
            doc = _document(
                title=title, body=body, lang=lang, origin=origin, categories=[]
            )
            counts["redirects"] += 1
        elif _is_category(title):
            name = title.split(":", 1)[1]
            intro, _ = render_wikitext(page["text"])
            items = "".join(
                f'<li><a href="{page_href(t)}">{html.escape(t)}</a></li>'
                for t in sorted(members.get(name, []), key=str.lower)
            )
            body = (
                f"{intro}<h2>{html.escape(ui['category_pages'])}</h2><ul>{items}</ul>"
            )
            doc = _document(
                title=title, body=body, lang=lang, origin=origin, categories=[]
            )
            counts["categories"] += 1
        else:
            body, cats = rendered[title]
            doc = _document(
                title=title, body=body, lang=lang, origin=origin, categories=cats
            )
            counts["pages"] += 1
        (out_dir / f"{_file_stem(title)}.html").write_text(doc, encoding="utf-8")

    terms = sorted(
        (
            p["title"]
            for p in pages
            if not p["redirect"] and not _is_category(p["title"])
        ),
        key=str.lower,
    )
    cats = sorted(
        (p["title"] for p in pages if _is_category(p["title"])), key=str.lower
    )

    def items(titles: List[str]) -> str:
        return "".join(
            f'<li><a href="{page_href(t)}">{html.escape(t)}</a></li>' for t in titles
        )

    index_body = (
        f"<h2>{html.escape(ui['terms'])} ({len(terms)})</h2><ul>{items(terms)}</ul>"
        f"<h2>{html.escape(ui['cats'])}</h2><ul>{items(cats)}</ul>"
    )
    index_title = workdir.name
    (out_dir / "index.html").write_text(
        _document(
            title=index_title,
            body=index_body,
            lang=lang,
            origin=origin,
            categories=[],
            page_title=f"{index_title} · MediaWiki preview",
        ),
        encoding="utf-8",
    )
    return {
        "preview_dir": str(out_dir),
        "index_path": str(out_dir / "index.html"),
        "lang": lang,
        "counts": counts,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Render encyclopedia/mediawiki/import.xml as local HTML pages."
    )
    parser.add_argument(
        "workdir", type=Path, help="Corpus directory (contains encyclopedia/)"
    )
    parser.add_argument(
        "--xml", type=Path, default=None, help="Explicit import.xml path"
    )
    args = parser.parse_args(argv)
    summary = build_preview(args.workdir, xml_path=args.xml)
    c = summary["counts"]
    print(
        f"[mediawiki-preview] pages={c['pages']} redirects={c['redirects']} "
        f"categories={c['categories']} → {summary['index_path']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
