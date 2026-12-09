"""SciELO repository implementation (search.scielo.org scraping)."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from semantic_corpus.core.exceptions import RepositoryError
from semantic_corpus.core.repository_interface import RepositoryInterface
from semantic_corpus.repositories._ids import pid_from_scielo_url, sanitize_paper_id
from semantic_corpus.repositories._scraper import RateLimitedSession


class SciELORepository(RepositoryInterface):
    """SciELO adapter using the public search portal and article pages."""

    def __init__(self) -> None:
        super().__init__()
        self.name = "SciELO"
        self.base_url = "https://www.scielo.org"
        self.search_url = "https://search.scielo.org/"
        self.http = RateLimitedSession(delay_seconds=1.5)

    def _extract_article_links(self, html: str) -> List[str]:
        soup = BeautifulSoup(html, "html.parser")
        links: List[str] = []
        for anchor in soup.select('a[href*="script=sci_arttext"]'):
            href = anchor.get("href")
            if not href:
                continue
            if href.startswith("//"):
                href = "https:" + href
            elif href.startswith("/"):
                href = urljoin(self.search_url, href)
            elif not href.startswith("http"):
                href = urljoin(self.search_url, href)
            if href not in links:
                links.append(href)
        return links

    @staticmethod
    def canonical_article_url(link: str) -> str:
        """Article URL without interface/translation params (the original text).

        The search portal lists one link per language (``&lang=``, ``&tlng=``)
        and sometimes per mirror; the pid identifies the article.
        """
        pid = pid_from_scielo_url(link)
        if not pid:
            return link
        parsed = urlparse(link)
        host = parsed.netloc or "www.scielo.org"
        # Keep the portal's scheme: several national mirrors fail over https.
        scheme = parsed.scheme or "http"
        return f"{scheme}://{host}/scielo.php?script=sci_arttext&pid={pid}"

    def _get_article(self, url: str) -> Optional[Any]:
        """GET an article page, retrying with the other scheme on failure."""
        response = self.http.get(url)
        if response:
            return response
        if url.startswith("https://"):
            return self.http.get("http://" + url[len("https://") :])
        if url.startswith("http://"):
            return self.http.get("https://" + url[len("http://") :])
        return None

    @staticmethod
    def _language_list(language: Any) -> List[str]:
        if not language:
            return []
        if isinstance(language, str):
            language = language.split(",")
        langs = [str(x).strip().lower() for x in language if str(x).strip()]
        if any(x in ("any", "all", "*") for x in langs):
            return []
        return langs

    def _extract_metadata(
        self, html: str, article_url: str, pid: Optional[str] = None
    ) -> Dict[str, Any]:
        soup = BeautifulSoup(html, "html.parser")
        pid = pid or pid_from_scielo_url(article_url)
        paper_id = sanitize_paper_id(pid or article_url)

        language = ""
        lang_meta = soup.select_one("meta[name='citation_language']")
        if lang_meta and lang_meta.get("content"):
            # "pt-BR" → "pt": compared against ISO 639-1 codes.
            language = lang_meta.get("content", "").strip().lower().split("-")[0]

        title = ""
        for selector in ("h1.title", ".title", "h1", "meta[name='citation_title']"):
            element = soup.select_one(selector)
            if not element:
                continue
            title = (
                element.get("content")
                if element.name == "meta"
                else element.get_text(strip=True)
            )
            if title:
                break

        # Prefer citation_author metas: the visible author blocks carry ORCID
        # links and footnote markers glued to the name.
        authors: List[str] = []
        for element in soup.select("meta[name='citation_author']"):
            name = element.get("content", "").strip()
            if name and name not in authors:
                authors.append(name)
        if not authors:
            for selector in (".authors", ".author"):
                for element in soup.select(selector):
                    name = element.get_text(strip=True)
                    if name and name not in authors:
                        authors.append(name)

        abstract = ""
        for selector in (".abstract", ".resumo", "meta[name='citation_abstract']"):
            element = soup.select_one(selector)
            if not element:
                continue
            abstract = (
                element.get("content")
                if element.name == "meta"
                else element.get_text(strip=True)
            )
            if abstract:
                break

        journal = ""
        journal_elem = soup.select_one("meta[name='citation_journal_title']")
        if journal_elem:
            journal = journal_elem.get("content", "")

        doi = ""
        doi_elem = soup.select_one("meta[name='citation_doi']")
        if doi_elem:
            doi = doi_elem.get("content", "")

        pdf_urls: List[str] = []
        for selector in (
            'a[href*="script=sci_pdf"]',
            'a[href*=".pdf"]',
            'meta[name="citation_pdf_url"]',
        ):
            for element in soup.select(selector):
                href = element.get("href") or element.get("content")
                if href:
                    if not href.startswith("http"):
                        parsed = urlparse(article_url)
                        href = f"{parsed.scheme}://{parsed.netloc}{href}"
                    if href not in pdf_urls:
                        pdf_urls.append(href)

        return {
            "paper_id": paper_id,
            "pid": pid,
            "url": article_url,
            "title": title,
            "abstract": abstract,
            "authors": authors,
            "journal": journal,
            "doi": doi,
            "pdf_urls": pdf_urls,
            "language": language,
            "source_repository": "scielo",
        }

    PAGE_SIZE = 20

    def search_papers(
        self,
        query: str,
        limit: int = 100,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        language: Any = None,
        **kwargs: Any,
    ) -> List[Dict[str, Any]]:
        """Search SciELO; return up to ``limit`` distinct articles.

        The portal lists every article once per language version and mirror,
        so links are grouped by pid and paged until ``limit`` articles are
        found. ``language`` ("es", "es,pt", …) keeps only articles whose full
        text is in one of those languages: SciELO usually has the full text
        in one language only (other "versions" are translated abstracts).
        """
        del start_date, end_date  # SciELO search portal has no stable date filter API.
        langs = self._language_list(language)

        seen_pids: set = set()
        results: List[Dict[str, Any]] = []
        self.last_search_stats = {"pages": 0, "links": 0, "skipped_language": 0}
        max_pages = max(1, -(-limit // self.PAGE_SIZE)) + 5
        start = 1  # the portal's ``from`` is 1-based
        for _page in range(max_pages):
            params: Dict[str, Any] = {
                "q": query,
                "count": self.PAGE_SIZE,
                "from": start,
                "output": "site",
                "format": "summary",
            }
            if langs:
                params["filter[la][]"] = langs
            response = self.http.get(self.search_url, params=params)
            if not response:
                if not results and _page == 0:
                    raise RepositoryError("SciELO search request failed")
                break
            links = self._extract_article_links(response.text)
            self.last_search_stats["pages"] += 1
            self.last_search_stats["links"] += len(links)
            new_pids = []
            for link in links:
                pid = pid_from_scielo_url(link)
                key = pid or link
                if key in seen_pids:
                    continue
                seen_pids.add(key)
                new_pids.append((pid, self.canonical_article_url(link)))
            if not new_pids:
                break
            for pid, url in new_pids:
                article_response = self._get_article(url)
                if not article_response:
                    continue
                meta = self._extract_metadata(article_response.text, url, pid=pid)
                if langs and meta.get("language") and meta["language"] not in langs:
                    self.last_search_stats["skipped_language"] += 1
                    continue
                results.append(meta)
                if len(results) >= limit:
                    return results
            start += self.PAGE_SIZE
        return results

    def _article_urls_for_pid(self, pid: str) -> List[str]:
        """Return likely SciELO article URLs for a pid across regional mirrors."""
        mirrors = (
            "www.scielo.br",
            "ve.scielo.org",
            "www.scielo.cl",
            "www.scielo.org.mx",
            "www.scielo.sa.cr",
        )
        return [
            f"https://{host}/scielo.php?script=sci_arttext&pid={pid}&lng=en"
            for host in mirrors
        ]

    def get_paper_metadata(self, paper_id: str) -> Dict[str, Any]:
        """Fetch SciELO metadata by pid or article URL."""
        if paper_id.startswith("http"):
            candidates = [paper_id]
        else:
            candidates = self._article_urls_for_pid(paper_id)

        for url in candidates:
            response = self._get_article(url)
            if response:
                # Some mirrors (scielo.br) redirect to a pid-less URL: keep the
                # pid from the requested URL so the paper id stays stable.
                return self._extract_metadata(
                    response.text, response.url, pid=pid_from_scielo_url(url)
                )

        raise RepositoryError(f"SciELO article not found: {paper_id}")

    def download_paper(
        self,
        paper_id: str,
        output_dir: Path,
        formats: List[str] = None,
    ) -> Dict[str, Any]:
        """Download SciELO HTML and optional PDF."""
        if formats is None:
            formats = ["html", "pdf"]

        metadata = self.get_paper_metadata(paper_id)
        safe_id = sanitize_paper_id(metadata["paper_id"])
        output_dir.mkdir(parents=True, exist_ok=True)
        downloaded_files: List[str] = []

        if "html" in formats:
            response = self.http.get(metadata["url"])
            if response:
                html_path = output_dir / f"{safe_id}.html"
                html_path.write_text(response.text, encoding="utf-8")
                downloaded_files.append(str(html_path))

        metadata_path = output_dir / f"{safe_id}_metadata.json"
        metadata_path.write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        downloaded_files.append(str(metadata_path))

        if "pdf" in formats:
            for pdf_url in metadata.get("pdf_urls") or []:
                pdf_response = self.http.get(pdf_url)
                if not pdf_response:
                    continue
                content_type = pdf_response.headers.get("content-type", "")
                if (
                    pdf_response.content.startswith(b"%PDF")
                    or "pdf" in content_type.lower()
                ):
                    pdf_path = output_dir / f"{safe_id}.pdf"
                    pdf_path.write_bytes(pdf_response.content)
                    downloaded_files.append(str(pdf_path))
                    break

        if not downloaded_files:
            raise RepositoryError(f"No files downloaded for {paper_id}")

        return {"success": True, "paper_id": safe_id, "files": downloaded_files}

    def get_repository_info(self) -> Dict[str, Any]:
        """Return SciELO repository metadata."""
        return {
            "name": self.name,
            "base_url": self.base_url,
            "description": (
                "SciELO is a multilingual open-access repository focused on "
                "Latin America, Spain, Portugal, and South Africa"
            ),
            "supported_formats": ["html", "pdf", "metadata"],
            "max_results_per_query": 20,
            "api_documentation": "https://search.scielo.org/",
            "notes": "Uses search.scielo.org HTML scraping; no public REST API.",
        }
