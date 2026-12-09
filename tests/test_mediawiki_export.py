"""MediaWiki export of encyclopedia entries (offline)."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from semantic_corpus.cluster_review.mediawiki_export import (
    MEDIAWIKI_EXPORT_NS,
    build_mediawiki,
    mediawiki_sha1,
    safe_page_title,
)

NS = {"mw": MEDIAWIKI_EXPORT_NS}


def _write_corpus(workdir: Path) -> None:
    (workdir / "encyclopedia").mkdir(parents=True)
    (workdir / "data" / "indexes" / "phrases").mkdir(parents=True)
    (workdir / "data" / "packets").mkdir(parents=True)
    (workdir / "query.json").write_text(
        json.dumps({"query": "plaguicidas salud"}), encoding="utf-8"
    )
    entries = [
        {
            "phrase": "plaguicidas",
            "display": "Plaguicidas",
            "wiki_lang": "es",
            "wiki_title": "Plaguicida",
            "wiki_url": "https://es.wikipedia.org/wiki/Plaguicida",
            "wikidata_id": "Q131656",
            "status": "resolved",
        },
        {
            "phrase": "pesticidas",
            "display": "Pesticidas",
            "wiki_lang": "es",
            "wiki_title": "Plaguicida",
            "wiki_url": "https://es.wikipedia.org/wiki/Plaguicida",
            "wikidata_id": "Q131656",
            "status": "resolved",
        },
        {
            "phrase": "riqueza",
            "display": "Riqueza",
            "wiki_lang": "es",
            "status": "ambiguous",
            "candidates": [
                {"title": "Riqueza", "snippet": "La <b>riqueza</b> &quot;x&quot;"},
                {"title": "Riqueza de especies", "snippet": ""},
            ],
        },
        {
            "phrase": "thumbnail tabela",
            "display": "Thumbnail [Tabela]",
            "status": "missing",
        },
    ]
    (workdir / "encyclopedia" / "entries.json").write_text(
        json.dumps({"params": {"lang": "es"}, "entries": entries}), encoding="utf-8"
    )
    (workdir / "data" / "indexes" / "phrases" / "phrases_terms.csv").write_text(
        "phrase,display,n_papers,paper_ids\n"
        "plaguicidas,Plaguicidas,2,P1;P2\n"
        "pesticidas,Pesticidas,1,P2\n"
        "riqueza,Riqueza,1,P1\n",
        encoding="utf-8",
    )
    (workdir / "data" / "packets" / "P1.json").write_text(
        json.dumps(
            {
                "title": "Uso de plaguicidas [revisión]",
                "authors": ["Pérez, Ana", "Gómez, Luis"],
                "journal": "Revista X",
                "doi": "10.1/abc",
                "url": "https://example.org/p1",
            }
        ),
        encoding="utf-8",
    )


def test_mediawiki_sha1_matches_mediawiki():
    # MediaWiki's stored rev_sha1 for empty text.
    assert mediawiki_sha1("") == "phoiac9h4m842xq45sp7s6u21eteeq1"


def test_safe_page_title():
    assert safe_page_title("thumbnail [tabela] #1") == "Thumbnail tabela 1"
    assert safe_page_title("  ") == ""


def test_build_mediawiki_writes_importable_xml(tmp_path: Path):
    _write_corpus(tmp_path)
    summary = build_mediawiki(tmp_path)

    assert summary["lang"] == "es"
    assert summary["counts"]["pages"] == 3  # Plaguicida (merged), Riqueza, Thumbnail
    assert summary["counts"]["redirects"] == 2  # Plaguicidas, Pesticidas

    root = ET.parse(summary["xml_path"]).getroot()
    assert root.tag == f"{{{MEDIAWIKI_EXPORT_NS}}}mediawiki"
    pages = {
        p.findtext("mw:title", namespaces=NS): p for p in root.findall("mw:page", NS)
    }
    assert "Category:Corpus plaguicidas salud" in pages
    assert (
        pages["Category:Corpus plaguicidas salud"].findtext("mw:ns", namespaces=NS)
        == "14"
    )

    text = pages["Plaguicida"].findtext("mw:revision/mw:text", namespaces=NS)
    assert "[https://es.wikipedia.org/wiki/Plaguicida Plaguicida]" in text
    assert "[https://www.wikidata.org/wiki/Q131656 Q131656]" in text
    assert "* plaguicidas (2 artículos)" in text
    assert "* pesticidas (1 artículos)" in text
    # Papers listed once even though both phrases cite P2; markup escaped.
    assert text.count("P2") == 1
    assert "<nowiki>Uso de plaguicidas [revisión]</nowiki>" in text
    assert "doi:[https://doi.org/10.1/abc 10.1/abc]" in text
    assert "[[Category:Términos con artículo en Wikipedia]]" in text

    redirect = pages["Pesticidas"].findtext("mw:revision/mw:text", namespaces=NS)
    assert redirect.strip() == "#REDIRECT [[Plaguicida]]"
    assert pages["Pesticidas"].find("mw:redirect", NS).get("title") == "Plaguicida"

    # export-0.11 requires page/revision ids, origin and sha1.
    ids = [p.findtext("mw:id", namespaces=NS) for p in pages.values()]
    assert len(set(ids)) == len(ids)
    rev = pages["Plaguicida"].find("mw:revision", NS)
    assert rev.findtext("mw:sha1", namespaces=NS) == mediawiki_sha1(text)
    assert rev.findtext("mw:origin", namespaces=NS)

    ambiguous = pages["Riqueza"].findtext("mw:revision/mw:text", namespaces=NS)
    assert "Riqueza de especies" in ambiguous
    assert '"x"' in ambiguous and "<b>" not in ambiguous
    assert "[[Category:Términos ambiguos]]" in ambiguous

    assert "Thumbnail Tabela" in pages
    wiki_files = sorted(p.name for p in Path(summary["pages_dir"]).glob("*.wiki"))
    assert "Plaguicida.wiki" in wiki_files


def test_mediawiki_step_in_pipeline_graph():
    from semantic_corpus.pipeline.steps import required_steps

    plan = required_steps(["mediawiki"], from_mode="existing")
    assert plan[-2:] == ["encyclopedia", "mediawiki"]
