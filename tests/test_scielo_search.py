"""SciELO search: one result per article (pid), paging, full-text language (offline)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from semantic_corpus.pipeline.actions import search_supports_language
from semantic_corpus.pipeline.config import PipelineOptions
from semantic_corpus.repositories.scielo import SciELORepository

# Article pid → full-text language.
ARTICLES = {f"S{i:03d}": ("es" if i % 3 else "pt") for i in range(1, 46)}


def _search_page(pids: List[str]) -> str:
    """Portal markup: each article listed per language version and per mirror."""
    links = []
    for pid in pids:
        base = f"//www.scielo.sa.cr/scielo.php?script=sci_arttext&pid={pid}"
        links += [
            f'<a href="{base}&lang=pt">o</a>',
            f'<a href="{base}&lng=pt&tlng=es">es</a>',
            f'<a href="{base}&lng=pt&tlng=en">en</a>',
            f'<a href="//www.scielosp.org/scielo.php?script=sci_arttext&pid={pid}&lang=pt">sp</a>',
        ]
    return "<html><body>" + "".join(links) + "</body></html>"


def _article(pid: str) -> str:
    return (
        "<html><head>"
        f'<meta name="citation_title" content="Title {pid}"/>'
        f'<meta name="citation_language" content="{ARTICLES[pid]}"/>'
        '<meta name="citation_author" content="Pérez, Ana"/>'
        "</head><body>"
        '<div class="author">Ana Pérez1http://orcid.org/0000</div>'
        "</body></html>"
    )


class _Resp:
    def __init__(self, text: str, url: str) -> None:
        self.text = text
        self.url = url


class FakeHttp:
    def __init__(self, page_size: int = 20) -> None:
        self.page_size = page_size
        self.search_params: List[Dict[str, Any]] = []

    def get(
        self, url: str, *, params: Optional[Dict[str, Any]] = None, timeout: int = 30
    ):
        if params is not None:
            self.search_params.append(dict(params))
            langs = params.get("filter[la][]") or []
            pids = [p for p, la in ARTICLES.items() if not langs or la in langs]
            start = int(params["from"]) - 1
            return _Resp(_search_page(pids[start : start + self.page_size]), url)
        pid = url.split("pid=")[1].split("&")[0]
        return _Resp(_article(pid), url)


def _repo() -> SciELORepository:
    repo = SciELORepository()
    repo.http = FakeHttp()
    return repo


def test_search_returns_distinct_articles_across_pages():
    repo = _repo()
    results = repo.search_papers("plaguicidas", limit=30)
    pids = [r["pid"] for r in results]
    assert len(pids) == 30
    assert len(set(pids)) == 30
    assert [p["from"] for p in repo.http.search_params] == [1, 21]
    # Canonical URL: original text, no lang/tlng params.
    assert results[0]["url"] == (
        "https://www.scielo.sa.cr/scielo.php?script=sci_arttext&pid=S001"
    )
    # Authors from citation metas, not the ORCID-glued visible block.
    assert results[0]["authors"] == ["Pérez, Ana"]


def test_search_language_filter():
    repo = _repo()
    results = repo.search_papers("plaguicidas", limit=10, language="pt")
    assert len(results) == 10
    assert {r["language"] for r in results} == {"pt"}
    assert repo.http.search_params[0]["filter[la][]"] == ["pt"]


def test_search_language_any_means_no_filter():
    repo = _repo()
    repo.search_papers("plaguicidas", limit=5, language="any")
    assert "filter[la][]" not in repo.http.search_params[0]


def test_search_stops_when_results_run_out():
    repo = _repo()
    results = repo.search_papers("plaguicidas", limit=500)
    assert len(results) == len(ARTICLES)


def test_paper_lang_defaults_to_encyclopedia_lang():
    def opts(**kw):
        return PipelineOptions(workdir=".", from_mode="existing", **kw)

    assert opts(encyclopedia_lang="es").effective_paper_langs() == ("es",)
    assert opts(encyclopedia_lang="es", paper_lang="es,pt").effective_paper_langs() == (
        "es",
        "pt",
    )
    assert opts(encyclopedia_lang="es", paper_lang="any").effective_paper_langs() == ()


def test_language_only_passed_to_adapters_that_declare_it():
    from semantic_corpus.repositories.kerwa import KerwaRepository

    assert search_supports_language(SciELORepository())
    # KERWA forwards **kwargs into its query string: must not receive language.
    assert not search_supports_language(KerwaRepository())


def test_publisher_html_text_skips_menu_and_references(tmp_path):
    from semantic_corpus.cluster_review.step2 import _plain_text_from_publisher_html

    page = tmp_path / "S001.html"
    page.write_text(
        "<html><body>"
        '<div id="toolBox">Services on Demand Journal SciELO Analytics</div>'
        '<div class="content">'
        '<div id="article-front"><p>Plaguicidas y salud</p></div>'
        '<div id="article-body"><p>Los plaguicidas afectan la salud.</p></div>'
        '<div id="article-back"><p>Environmental Pollution 2020</p></div>'
        "</div></body></html>",
        encoding="utf-8",
    )
    text = _plain_text_from_publisher_html(page, max_chars=10000)
    assert "Plaguicidas y salud" in text
    assert "afectan la salud" in text
    assert "Services on Demand" not in text
    assert "Environmental Pollution" not in text
