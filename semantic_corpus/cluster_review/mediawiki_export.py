"""Export ``encyclopedia/entries.json`` as MediaWiki pages.

Offline: reads only files already in the workdir (no Wikipedia calls).

Outputs under ``<workdir>/encyclopedia/mediawiki/``:

- ``import.xml`` — MediaWiki export format 0.11, importable with
  ``Special:Import`` or ``php maintenance/importDump.php``.
- ``pages/<Title>.wiki`` — the same wikitext, one file per page, for review
  or copy-paste.

One page per Wikipedia article (phrases that resolve to the same article are
merged); each corpus phrase whose display differs from the page title becomes a
``#REDIRECT``. Each term page lists the corpus papers that use it, read from
``phrases_terms.csv`` and ``data/packets/{id}.json``.
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

MEDIAWIKI_EXPORT_NS = "http://www.mediawiki.org/xml/export-0.11/"
MEDIAWIKI_EXPORT_VERSION = "0.11"
MEDIAWIKI_CONTRIBUTOR = "semantic_corpus"
MAX_CANDIDATES = 5

# Labels for the languages the corpora use; anything else falls back to English.
_LABELS: Dict[str, Dict[str, str]] = {
    "en": {
        "intro": "'''{title}''' is a term found in the corpus ''{corpus}''.",
        "wikipedia": "Wikipedia",
        "wikipedia_link": "Article in Wikipedia ({lang})",
        "wikidata": "Wikidata item",
        "ambiguous": "The term is ambiguous. Possible Wikipedia articles:",
        "missing": "No Wikipedia article was found for this term.",
        "forms": "Forms in the corpus",
        "papers_n": "{n} papers",
        "papers": "Corpus papers",
        "cat_corpus": "Corpus {corpus}",
        "cat_resolved": "Terms with a Wikipedia article",
        "cat_ambiguous": "Ambiguous terms",
        "cat_missing": "Terms without a Wikipedia article",
        "cat_page": "Terms extracted by semantic_corpus from the corpus ''{corpus}''.",
    },
    "es": {
        "intro": "'''{title}''' es un término del corpus ''{corpus}''.",
        "wikipedia": "Wikipedia",
        "wikipedia_link": "Artículo en Wikipedia ({lang})",
        "wikidata": "Ítem de Wikidata",
        "ambiguous": "El término es ambiguo. Artículos posibles en Wikipedia:",
        "missing": "No se encontró un artículo de Wikipedia para este término.",
        "forms": "Formas en el corpus",
        "papers_n": "{n} artículos",
        "papers": "Artículos del corpus",
        "cat_corpus": "Corpus {corpus}",
        "cat_resolved": "Términos con artículo en Wikipedia",
        "cat_ambiguous": "Términos ambiguos",
        "cat_missing": "Términos sin artículo en Wikipedia",
        "cat_page": "Términos extraídos por semantic_corpus del corpus ''{corpus}''.",
    },
    "pt": {
        "intro": "'''{title}''' é um termo do corpus ''{corpus}''.",
        "wikipedia": "Wikipédia",
        "wikipedia_link": "Artigo na Wikipédia ({lang})",
        "wikidata": "Item do Wikidata",
        "ambiguous": "O termo é ambíguo. Artigos possíveis na Wikipédia:",
        "missing": "Não foi encontrado um artigo da Wikipédia para este termo.",
        "forms": "Formas no corpus",
        "papers_n": "{n} artigos",
        "papers": "Artigos do corpus",
        "cat_corpus": "Corpus {corpus}",
        "cat_resolved": "Termos com artigo na Wikipédia",
        "cat_ambiguous": "Termos ambíguos",
        "cat_missing": "Termos sem artigo na Wikipédia",
        "cat_page": "Termos extraídos pelo semantic_corpus do corpus ''{corpus}''.",
    },
}

# Canonical namespace name: recognised by every MediaWiki, whatever its language.
CATEGORY_NS = "Category"

# Characters MediaWiki forbids in page titles.
_BAD_TITLE_CHARS = re.compile(r"[#<>\[\]|{}_]")
_TAG_RE = re.compile(r"<[^>]+>")


def _labels(lang: str) -> Dict[str, str]:
    return _LABELS.get((lang or "en").split("-")[0].lower(), _LABELS["en"])


def safe_page_title(raw: str) -> str:
    """Return a valid MediaWiki title (forbidden chars → space, first letter up)."""
    title = _BAD_TITLE_CHARS.sub(" ", str(raw or ""))
    title = re.sub(r"\s+", " ", title).strip().strip("/").strip()
    if not title:
        return ""
    return title[0].upper() + title[1:]


def _file_stem(title: str) -> str:
    stem = re.sub(r'[\\/:*?"<>|]', "_", title).strip(". ")
    return stem or "page"


def _nowiki(text: str) -> str:
    """Escape text so wiki markup in titles/authors is shown literally."""
    text = str(text or "").replace("\n", " ").strip()
    if re.search(r"[\[\]{}<>|'=~]", text):
        return "<nowiki>" + text.replace("</nowiki>", "") + "</nowiki>"
    return text


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _corpus_name(workdir: Path) -> str:
    for name in ("query.json", "corpus.json"):
        data = _load_json(workdir / name)
        if isinstance(data, dict) and data.get("query"):
            return str(data["query"]).strip()
    return workdir.name


def _phrase_papers(workdir: Path) -> Dict[str, Tuple[int, List[str]]]:
    """phrase → (n_papers, paper_ids) from ``phrases_terms.csv``."""
    from semantic_corpus.pipeline.flat_corpus import phrases_index_dir

    path = phrases_index_dir(workdir) / "phrases_terms.csv"
    out: Dict[str, Tuple[int, List[str]]] = {}
    if not path.is_file():
        return out
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            phrase = (row.get("phrase") or "").strip().lower()
            if not phrase:
                continue
            ids = [p for p in (row.get("paper_ids") or "").split(";") if p.strip()]
            try:
                n = int(float(row.get("n_papers") or len(ids)))
            except ValueError:
                n = len(ids)
            out[phrase] = (n, ids)
    return out


def _paper_meta(workdir: Path, paper_id: str, cache: Dict[str, Dict]) -> Dict:
    if paper_id not in cache:
        meta: Dict[str, Any] = {}
        for folder in (workdir / "data" / "packets", workdir):
            data = _load_json(folder / f"{paper_id}.json")
            if isinstance(data, dict):
                meta = data
                break
        cache[paper_id] = meta
    return cache[paper_id]


def _authors_text(authors: Any) -> str:
    if isinstance(authors, str):
        names = [a.strip() for a in authors.split(",") if a.strip()]
    elif isinstance(authors, list):
        names = []
        for a in authors:
            if isinstance(a, dict):
                a = a.get("fullName") or a.get("name") or ""
            if str(a).strip():
                names.append(str(a).strip())
    else:
        names = []
    if not names:
        return ""
    if len(names) > 3:
        return f"{names[0]} et al."
    return "; ".join(names)


def _paper_line(paper_id: str, meta: Dict[str, Any]) -> str:
    title = meta.get("title") or paper_id
    url = meta.get("url") or ""
    doi = (meta.get("doi") or "").strip()
    parts: List[str] = []
    authors = _authors_text(meta.get("authors") or meta.get("authorString"))
    if authors:
        parts.append(_nowiki(authors).rstrip(".") + ".")
    if url.startswith("http"):
        parts.append(f"[{url} {_nowiki(title)}].")
    else:
        parts.append(f"''{_nowiki(title)}''.")
    journal = meta.get("journal") or meta.get("journalTitle") or ""
    if journal:
        parts.append(f"''{_nowiki(journal)}''.")
    if doi:
        parts.append(f"doi:[https://doi.org/{doi} {doi}]")
    return "* " + " ".join(parts)


def _group_entries(entries: List[Dict[str, Any]]) -> "OrderedDict[str, Dict]":
    """Merge entries that resolve to the same Wikipedia article into one page."""
    pages: "OrderedDict[str, Dict]" = OrderedDict()
    for entry in entries:
        status = entry.get("status") or "missing"
        if status == "resolved" and entry.get("wiki_title"):
            raw_title = entry["wiki_title"]
        else:
            raw_title = entry.get("display") or entry.get("phrase") or ""
        title = safe_page_title(raw_title)
        if not title:
            continue
        page = pages.get(title.lower())
        if page is None:
            page = {"title": title, "status": status, "entry": entry, "phrases": []}
            pages[title.lower()] = page
        elif page["status"] != "resolved" and status == "resolved":
            page["status"], page["entry"] = status, entry
        page["phrases"].append(entry)
    return pages


def page_wikitext(
    page: Dict[str, Any],
    *,
    corpus: str,
    lang: str,
    phrase_papers: Dict[str, Tuple[int, List[str]]],
    paper_meta: Any,
) -> str:
    """Wikitext for one term page."""
    L = _labels(lang)
    cat_ns = CATEGORY_NS
    entry = page["entry"]
    status = page["status"]
    lines: List[str] = [L["intro"].format(title=page["title"], corpus=_nowiki(corpus))]

    lines += ["", f"== {L['wikipedia']} =="]
    if status == "resolved" and entry.get("wiki_url"):
        wiki_lang = entry.get("wiki_lang") or lang
        lines.append(
            f"* {L['wikipedia_link'].format(lang=wiki_lang)}: "
            f"[{entry['wiki_url']} {_nowiki(entry.get('wiki_title') or page['title'])}]"
        )
    elif status == "ambiguous":
        lines.append(L["ambiguous"])
        wiki_lang = entry.get("wiki_lang") or lang
        for cand in (entry.get("candidates") or [])[:MAX_CANDIDATES]:
            ctitle = cand.get("title")
            if not ctitle:
                continue
            url = f"https://{wiki_lang}.wikipedia.org/wiki/" + ctitle.replace(" ", "_")
            snippet = html.unescape(_TAG_RE.sub("", cand.get("snippet") or "")).strip()
            tail = f" — {_nowiki(snippet[:160])}" if snippet else ""
            lines.append(f"* [{url} {_nowiki(ctitle)}]{tail}")
    else:
        lines.append(L["missing"])
    if entry.get("wikidata_id") and status == "resolved":
        qid = entry["wikidata_id"]
        lines.append(f"* {L['wikidata']}: [https://www.wikidata.org/wiki/{qid} {qid}]")

    paper_ids: List[str] = []
    form_lines: List[str] = []
    for item in page["phrases"]:
        phrase = (item.get("phrase") or "").strip().lower()
        n, ids = phrase_papers.get(phrase, (0, []))
        label = _nowiki(item.get("phrase") or phrase)
        form_lines.append(
            f"* {label} ({L['papers_n'].format(n=n)})" if n else f"* {label}"
        )
        for pid in ids:
            if pid not in paper_ids:
                paper_ids.append(pid)
    lines += ["", f"== {L['forms']} =="] + form_lines

    if paper_ids:
        lines += ["", f"== {L['papers']} =="]
        lines += [_paper_line(pid, paper_meta(pid)) for pid in paper_ids]

    status_cat = {
        "resolved": L["cat_resolved"],
        "ambiguous": L["cat_ambiguous"],
    }.get(status, L["cat_missing"])
    lines += [
        "",
        f"[[{cat_ns}:{safe_page_title(L['cat_corpus'].format(corpus=corpus))}]]",
        f"[[{cat_ns}:{status_cat}]]",
    ]
    return "\n".join(lines) + "\n"


def mediawiki_sha1(text: str) -> str:
    """SHA-1 of the text in base 36, padded to 31 chars, as MediaWiki stores it."""
    value = int(hashlib.sha1(text.encode("utf-8")).hexdigest(), 16)
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while value:
        value, rem = divmod(value, 36)
        out = digits[rem] + out
    return out.rjust(31, "0")


def _xml_page(
    root: ET.Element,
    page_id: int,
    title: str,
    text: str,
    ns: int,
    timestamp: str,
    redirect_to: Optional[str] = None,
) -> None:
    """Append one ``<page>`` in export-0.11 element order.

    Page/revision ids are local to the file: MediaWiki assigns its own ids
    to new pages on import.
    """
    page = ET.SubElement(root, "page")
    ET.SubElement(page, "title").text = title
    ET.SubElement(page, "ns").text = str(ns)
    ET.SubElement(page, "id").text = str(page_id)
    if redirect_to:
        ET.SubElement(page, "redirect", {"title": redirect_to})
    rev = ET.SubElement(page, "revision")
    ET.SubElement(rev, "id").text = str(page_id)
    ET.SubElement(rev, "timestamp").text = timestamp
    contrib = ET.SubElement(rev, "contributor")
    ET.SubElement(contrib, "username").text = MEDIAWIKI_CONTRIBUTOR
    ET.SubElement(rev, "comment").text = "Imported from semantic_corpus encyclopedia"
    ET.SubElement(rev, "origin").text = str(page_id)
    ET.SubElement(rev, "model").text = "wikitext"
    ET.SubElement(rev, "format").text = "text/x-wiki"
    node = ET.SubElement(
        rev,
        "text",
        {"bytes": str(len(text.encode("utf-8"))), "xml:space": "preserve"},
    )
    node.text = text
    ET.SubElement(rev, "sha1").text = mediawiki_sha1(text)


def build_mediawiki(
    workdir: Path,
    *,
    lang: Optional[str] = None,
    write_pages: bool = True,
    preview: bool = True,
) -> Dict[str, Any]:
    """Write ``encyclopedia/mediawiki/import.xml`` (+ ``pages/*.wiki``).

    With ``preview`` (default) also render ``preview/*.html``, a local
    MediaWiki-style view of the same pages (see ``mediawiki_preview``).
    """
    workdir = Path(workdir)
    entries_path = workdir / "encyclopedia" / "entries.json"
    doc = _load_json(entries_path)
    if not isinstance(doc, dict) or not isinstance(doc.get("entries"), list):
        from semantic_corpus.core.exceptions import CorpusError

        raise CorpusError(
            f"Missing or invalid {entries_path}; run the encyclopedia step first"
        )

    lang = lang or (doc.get("params") or {}).get("lang") or "en"
    L = _labels(lang)
    cat_ns = CATEGORY_NS
    corpus = _corpus_name(workdir)
    phrase_papers = _phrase_papers(workdir)
    meta_cache: Dict[str, Dict] = {}

    def paper_meta(pid: str) -> Dict[str, Any]:
        return _paper_meta(workdir, pid, meta_cache)

    pages = _group_entries(doc["entries"])
    out_dir = workdir / "encyclopedia" / "mediawiki"
    pages_dir = out_dir / "pages"
    out_dir.mkdir(parents=True, exist_ok=True)
    if write_pages:
        pages_dir.mkdir(parents=True, exist_ok=True)
        for old in pages_dir.glob("*.wiki"):
            old.unlink()

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    root = ET.Element(
        "mediawiki",
        {
            "xmlns": MEDIAWIKI_EXPORT_NS,
            "version": MEDIAWIKI_EXPORT_VERSION,
            "xml:lang": lang,
        },
    )

    counts = {"pages": 0, "redirects": 0, "categories": 0}
    taken = {key for key in pages}

    def emit(
        title: str, text: str, ns: int = 0, redirect_to: Optional[str] = None
    ) -> None:
        page_id = sum(counts.values()) + 1
        _xml_page(root, page_id, title, text, ns, timestamp, redirect_to)
        if write_pages:
            stem = _file_stem(title)
            (pages_dir / f"{stem}.wiki").write_text(text, encoding="utf-8")

    for page in pages.values():
        text = page_wikitext(
            page,
            corpus=corpus,
            lang=lang,
            phrase_papers=phrase_papers,
            paper_meta=paper_meta,
        )
        emit(page["title"], text)
        counts["pages"] += 1
        for item in page["phrases"]:
            # The corpus form ("plaguicidas"), so searching the wiki for the
            # word as written in the papers lands on the article page.
            alias = safe_page_title(item.get("phrase") or item.get("display") or "")
            if alias and alias.lower() not in taken:
                taken.add(alias.lower())
                emit(
                    alias,
                    f"#REDIRECT [[{page['title']}]]\n",
                    redirect_to=page["title"],
                )
                counts["redirects"] += 1

    # Category pages (namespace 14) so the categories are not red links.
    cat_titles = [
        (
            safe_page_title(L["cat_corpus"].format(corpus=corpus)),
            L["cat_page"].format(corpus=_nowiki(corpus)),
        ),
        (L["cat_resolved"], ""),
        (L["cat_ambiguous"], ""),
        (L["cat_missing"], ""),
    ]
    for cat_title, body in cat_titles:
        emit(f"{cat_ns}:{cat_title}", (body or cat_title) + "\n", ns=14)
        counts["categories"] += 1

    ET.indent(root, space="  ")
    xml_path = out_dir / "import.xml"
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    xml_path.write_bytes(xml_bytes)

    preview_index: Optional[str] = None
    if preview:
        from semantic_corpus.cluster_review.mediawiki_preview import build_preview

        preview_index = build_preview(workdir, xml_path=xml_path)["index_path"]

    return {
        "xml_path": str(xml_path),
        "pages_dir": str(pages_dir) if write_pages else None,
        "preview_index": preview_index,
        "lang": lang,
        "corpus": corpus,
        "counts": counts,
    }
