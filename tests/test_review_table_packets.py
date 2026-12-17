"""Review table finds downloads in data/packets/ (post-merge Europe PMC layout)."""

import json
from pathlib import Path

from semantic_corpus.corpus_review.review_table import (
    _paper_has_file,
    build_review_rows_from_search_results,
)


def _write(path: Path, text: str = "content") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_review_rows_see_flat_packets_and_legacy_files(tmp_path: Path):
    results = [
        {"pmcid": "PMC1", "title": "Packets paper"},
        {"pmcid": "PMC2", "title": "Legacy paper"},
        {"pmcid": "PMC3", "title": "Metadata only"},
    ]
    (tmp_path / "search_results.json").write_text(json.dumps(results), encoding="utf-8")
    packets = tmp_path / "data" / "packets"
    _write(packets / "PMC1.xml")
    _write(packets / "PMC1.pdf")
    _write(packets / "PMC1.pdf.html")  # Docling output from the PDF
    _write(packets / "PMC3.json")
    _write(tmp_path / "PMC2.xml")
    _write(tmp_path / "PMC2.html")

    rows = build_review_rows_from_search_results(tmp_path / "search_results.json")
    by_id = {r["paper_id"]: r for r in rows}

    p1 = by_id["europe_pmc_PMC1"]
    assert (p1["has_xml"], p1["has_html"], p1["has_pdf"]) == (True, True, True)
    assert p1["pdf_path"].endswith("PMC1.pdf")
    p2 = by_id["europe_pmc_PMC2"]
    assert (p2["has_xml"], p2["has_html"], p2["has_pdf"]) == (True, True, False)
    p3 = by_id["europe_pmc_PMC3"]
    assert (p3["has_xml"], p3["has_html"], p3["has_pdf"]) == (False, False, False)


def test_paper_has_file_checks_bagit_then_packets(tmp_path: Path):
    _write(tmp_path / "data" / "documents" / "pdf" / "A.pdf")
    _write(tmp_path / "data" / "packets" / "B.html")
    _write(tmp_path / "data" / "packets" / "C.pdf.xml")
    _write(tmp_path / "data" / "packets" / "D.pdf", "")  # empty: not a download

    assert _paper_has_file(tmp_path, "A", "pdf")
    assert _paper_has_file(tmp_path, "B", "html")
    assert _paper_has_file(tmp_path, "C", "xml")
    assert not _paper_has_file(tmp_path, "D", "pdf")
    assert not _paper_has_file(tmp_path, "A", "xml")
