"""Non-Europe-PMC repositories produce the same flat packets as Europe PMC."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

from semantic_corpus.pipeline.flat_corpus import (
    find_pdf,
    load_paper_json,
    packets_dir,
    paper_collect_done,
    paper_has_text,
)
from semantic_corpus.pipeline.remote_packets import (
    fetch_generic_packet,
    supports_packet_streams,
)
from semantic_corpus.repositories.europe_pmc import EuropePMCRepository
from semantic_corpus.repositories.scielo import SciELORepository

PDF_BYTES = b"%PDF-1.4\n" + b"0" * 2048 + b"\n%%EOF\n"


class FakeLatamRepository:
    """Mimics the base-signature Latin American adapters (SciELO, CONICET...)."""

    name = "fake_latam"

    def __init__(self) -> None:
        self.calls: List[Dict[str, Any]] = []

    def download_paper(
        self, paper_id: str, output_dir: Path, formats: List[str] = None
    ):
        self.calls.append({"paper_id": paper_id, "formats": list(formats or [])})
        output_dir.mkdir(parents=True, exist_ok=True)
        # Real adapters sanitize ids / URLs into filesystem-safe names.
        safe = re.sub(r"[^\w.\-]+", "_", paper_id).strip("_")
        meta = output_dir / f"{safe}_metadata.json"
        meta.write_text(
            json.dumps(
                {
                    "paper_id": paper_id,
                    "title": "Glifosato y salud",
                    "abstract": "Estudio sobre exposición a glifosato en Entre Ríos.",
                }
            ),
            encoding="utf-8",
        )
        files = [str(meta)]
        if "html" in (formats or []):
            html = output_dir / f"{safe}.html"
            html.write_text("<html><body>Glifosato</body></html>", encoding="utf-8")
            files.append(str(html))
        if "pdf" in (formats or []):
            pdf = output_dir / f"{safe}.pdf"
            pdf.write_bytes(PDF_BYTES)
            files.append(str(pdf))
        return {"success": True, "paper_id": safe, "files": files}


def test_signature_detection() -> None:
    assert supports_packet_streams(EuropePMCRepository())
    assert not supports_packet_streams(SciELORepository())
    assert not supports_packet_streams(FakeLatamRepository())


def test_collect_writes_flat_packet(tmp_path: Path) -> None:
    repo = FakeLatamRepository()
    result = fetch_generic_packet(
        repo,
        "scielo_S0001",
        tmp_path,
        formats=["xml"],
        paper_meta={"paper_id": "scielo_S0001", "url": "https://example.org/a"},
    )
    assert result["success"] is True
    # collect asks for text (not PDF), using the article URL from the search hit
    assert repo.calls == [{"paper_id": "https://example.org/a", "formats": ["html"]}]

    pkt = packets_dir(tmp_path)
    assert (pkt / "scielo_S0001.json").is_file()
    assert (pkt / "scielo_S0001.html").is_file()
    assert not (pkt / ".staging").exists()

    meta = load_paper_json(tmp_path, "scielo_S0001")
    assert meta["title"] == "Glifosato y salud"
    assert meta["repository"] == "fake_latam"
    assert meta["_collect_xml"] == "unavailable"
    # collect resume treats it as done; phrases can use the abstract
    assert paper_collect_done(tmp_path, "scielo_S0001")
    assert paper_has_text(tmp_path, "scielo_S0001")


def test_pdfs_step_adds_pdf_without_clobbering_json(tmp_path: Path) -> None:
    repo = FakeLatamRepository()
    fetch_generic_packet(
        repo,
        "conicet_11336_1",
        tmp_path,
        formats=["xml"],
        paper_meta={"paper_id": "conicet_11336_1", "note": "keep"},
    )
    result = fetch_generic_packet(
        repo,
        "conicet_11336_1",
        tmp_path,
        formats=["pdf"],
        paper_meta={"paper_id": "conicet_11336_1"},
    )
    assert result["success"] is True
    assert find_pdf(tmp_path, "conicet_11336_1") is not None
    assert load_paper_json(tmp_path, "conicet_11336_1")["note"] == "keep"


def test_adapter_error_is_soft(tmp_path: Path) -> None:
    class Broken(FakeLatamRepository):
        def download_paper(self, paper_id, output_dir, formats=None):
            raise RuntimeError("site down")

    result = fetch_generic_packet(
        Broken(),
        "uba_1",
        tmp_path,
        formats=["xml"],
        paper_meta={"paper_id": "uba_1", "abstract": "texto"},
    )
    assert result["success"] is False
    assert "site down" in result["error"]
    # search metadata is still kept as a packet
    assert load_paper_json(tmp_path, "uba_1")["abstract"] == "texto"
