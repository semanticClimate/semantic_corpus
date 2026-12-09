"""Packets for repositories other than Europe PMC (SciELO, CONICET, Redalyc, ...).

``pipeline collect`` / ``pipeline pdfs`` call ``repo.download_paper`` with the
Europe PMC stream signature (``paper=``, ``streams=``, ``use_docling_xml=``)
and expect flat packet files under ``data/packets/``::

    {id}.json      metadata (+ abstract, used by ``phrases`` when there is no XML)
    {id}.pdf       native PDF (lazy, ``pdfs`` step)
    {id}.pdf.xml   Docling PDF -> XML (``pdfs`` step)
    {id}.html      landing / full-text HTML when the repository provides it

The Latin American adapters implement only the base
``RepositoryInterface.download_paper(paper_id, output_dir, formats)`` and write
``{safe_id}_metadata.json`` / ``{safe_id}.pdf`` / ``{safe_id}.html``.  This
module bridges the two contracts so every repository in ``RepositoryFactory``
feeds the same ``corpus -> phrases -> clusters -> encyclopedia`` steps.
"""

from __future__ import annotations

import inspect
import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

# Keyword arguments of the Europe PMC stream-aware ``download_paper``.
STREAM_KWARGS = ("paper", "streams", "use_docling_xml")

# ``_collect_xml`` value: repository has no native full-text XML.
COLLECT_XML_UNAVAILABLE = "unavailable"

STAGING_DIRNAME = ".staging"
METADATA_SUFFIX = "_metadata.json"


def supports_packet_streams(repo: Any) -> bool:
    """True when ``repo.download_paper`` accepts the Europe PMC stream kwargs."""
    try:
        params = inspect.signature(repo.download_paper).parameters
    except (TypeError, ValueError):
        return False
    if any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values()):
        return True
    return all(name in params for name in STREAM_KWARGS)


def _source_id(stem: str, paper_meta: Dict[str, Any]) -> str:
    """Identifier the repository adapter understands.

    Prefer the article URL from the search hit: scraper adapters resolve it
    directly, while a bare id may need guessing (e.g. SciELO pid → country site).
    """
    url = str(paper_meta.get("url") or "").strip()
    if url.startswith("http"):
        return url
    for key in ("paper_id", "id", "handle"):
        value = str(paper_meta.get(key) or "").strip()
        if value:
            return value
    return stem


def _merge_packet_json(path: Path, updates: Dict[str, Any]) -> None:
    """Create or extend ``{id}.json`` without clobbering existing values."""
    data: Dict[str, Any] = {}
    if path.is_file():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data = loaded
        except (OSError, json.JSONDecodeError):
            data = {}
    for key, value in updates.items():
        if key.startswith("_"):
            data[key] = value  # pipeline bookkeeping always wins
        elif value not in (None, "", [], {}) and not data.get(key):
            data[key] = value
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def fetch_generic_packet(
    repo: Any,
    stem: str,
    workdir: Path,
    *,
    formats: Optional[List[str]] = None,
    paper_meta: Optional[Dict[str, Any]] = None,
    use_docling_xml: bool = False,
) -> Dict[str, Any]:
    """Download one paper with a base-signature adapter into ``data/packets/``.

    ``formats`` uses pipeline vocabulary: ``["xml"]`` (collect: metadata + HTML,
    no PDF) or ``["pdf"]`` (lazy ``pdfs`` step, optionally Docling).
    Returns a dict shaped like the Europe PMC ``download_paper`` result.
    """
    from semantic_corpus.pipeline.flat_corpus import (
        ensure_packets_dir,
        find_best_xml,
        find_pdf,
        find_pdf_xml,
        path_json,
        path_pdf,
        path_pdf_xml,
    )

    workdir = Path(workdir)
    paper_meta = dict(paper_meta or {})
    fmt = [f.strip().lower() for f in (formats or ["xml"]) if f and str(f).strip()]
    want_pdf = "pdf" in fmt
    # Adapters ignore formats they do not support (e.g. CONICET has no HTML).
    repo_formats = ["pdf"] if want_pdf else ["html"]

    pkt = ensure_packets_dir(workdir)
    staging = pkt / STAGING_DIRNAME / stem
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True, exist_ok=True)

    notes: List[str] = []
    files_out: List[str] = []
    error: Optional[str] = None
    staged: List[Path] = []
    try:
        result = repo.download_paper(
            _source_id(stem, paper_meta), staging, repo_formats
        )
        staged = [Path(f) for f in (result or {}).get("files") or []]
    except Exception as exc:  # adapter failures are soft: keep search metadata
        error = str(exc)
        notes.append("download-error")

    # --- metadata -> {id}.json -------------------------------------------
    meta = dict(paper_meta)
    for f in staged:
        if f.name.endswith(METADATA_SUFFIX) and f.is_file():
            try:
                loaded = json.loads(f.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    meta.update(
                        {k: v for k, v in loaded.items() if v not in (None, "")}
                    )
            except (OSError, json.JSONDecodeError):
                pass
    meta.setdefault("paper_id", stem)
    meta.setdefault("repository", getattr(repo, "name", "") or "")
    if find_best_xml(workdir, stem) is None:
        meta["_collect_xml"] = COLLECT_XML_UNAVAILABLE
    _merge_packet_json(path_json(workdir, stem), meta)
    files_out.append(str(path_json(workdir, stem)))
    notes.append("json")

    # --- documents -> {id}.pdf / {id}.html (never overwrite) --------------
    for f in staged:
        if not f.is_file() or f.name.endswith(METADATA_SUFFIX):
            continue
        suffix = f.suffix.lower()
        if suffix not in (".pdf", ".html", ".htm"):
            continue
        target = pkt / f"{stem}{'.html' if suffix == '.htm' else suffix}"
        if suffix == ".pdf" and find_pdf(workdir, stem) is not None:
            continue
        if target.exists():
            continue
        shutil.move(str(f), str(target))
        files_out.append(str(target))
        notes.append(suffix.lstrip("."))

    # --- Docling PDF -> {id}.pdf.xml ---------------------------------------
    pdf_path = find_pdf(workdir, stem)
    if use_docling_xml and pdf_path is not None and find_pdf_xml(workdir, stem) is None:
        from semantic_corpus.repositories.epmc_streams import maybe_docling_pdf_to_xml

        made = maybe_docling_pdf_to_xml(pdf_path, path_pdf_xml(workdir, stem))
        if made is not None:
            files_out.append(str(made))
            notes.append("xml-from-pdf")
            _merge_packet_json(path_json(workdir, stem), {"_collect_xml": "ok"})
        else:
            notes.append("docling-miss")

    shutil.rmtree(staging, ignore_errors=True)
    try:
        (pkt / STAGING_DIRNAME).rmdir()  # only when empty
    except OSError:
        pass

    success = error is None and (not want_pdf or path_pdf(workdir, stem).is_file())
    out: Dict[str, Any] = {
        "success": success,
        "paper_id": stem,
        "files": files_out,
        "streams": notes,
    }
    if error:
        out["error"] = error
    elif want_pdf and not success:
        out["error"] = "no PDF available from repository"
    return out
