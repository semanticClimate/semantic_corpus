# Module — Literature repositories

**Logical module:** `repositories`  
**Package:** `semantic_corpus.repositories`  
**JOSS focus:** separate paper; code stays **in this repo**  
**Owner focus:** Larisa Beni  
**Co-authors (all papers):** Renu Kumari, Peter Murray-Rust  
**Spec:** [`MODULE_SPEC.md`](../../../semantic_corpus/MODULE_SPEC.md) · **Metadata:** `semantic_corpus/repositories/module.yaml`

---

## Purpose

Provide a **declarative template system** to **download, parse, and semantify** scholarly content from **remote open repositories**, then **emit a content stream** under a **repository-independent schema** that other applications (`corpus`, `phrases_kg`, encyclopedia, chatbot, …) can consume without knowing the source wire format.

This module is intended to **replace [pygetpapers](https://github.com/petermr/pygetpapers)** as the harvest front-end for personal corpora, while keeping proven Europe PMC behaviour available—likely by **including [pyeuropepmc](https://github.com/) / Europe PMC client code as one backend option** rather than requiring users to run pygetpapers separately.

---

## In scope

| Capability | Intent |
|------------|--------|
| **Declarative templates** | Repository profiles + query/pilot YAML (Boolean query, dates, limits, formats) so new sources are mostly config, not new Python |
| **Download** | Search + fetch metadata and full text (PDF/XML/HTML) from remote OA sources |
| **Parse** | Source-specific response → normalised hit / document records |
| **Semantify** | Map into the shared content model (stable IDs, sectionable text / blocks) enough to emit the stream |
| **Content stream** | Repository-independent schema carried as **MediaWiki templates** (JSON/`indexed_text` twin) — [content_stream_template.md](content_stream_template.md) |
| **Illustrative sources** | Europe PMC (reference API path); Global South / non-EN (SciELO, Redalyc, CONICET, LA IRs; South Asia where access-ethical) |
| **JOSS demos** | Small, reproducible pilots (`limit`-bounded) showing template → stream → consumer |

Existing adapters under `semantic_corpus/repositories/` (EPMC, OpenAlex, SciELO, Redalyc, CONICET, LA IRs, …) are the starting implementation surface; the **product claim** is the declarative + stream architecture, not “N scrapers forever.”

---

## Out of scope

| Belongs elsewhere | Module |
|-------------------|--------|
| Long-term BagIt packing, review UI, corpus membership | [corpus](../corpus/overview.md) (consumes the stream) |
| Phrase inventories / bipartite KG science | [phrases_kg](../phrases_kg/overview.md) |
| Chatbot / encyclopedia product UX | Sibling modules |
| Production IR operations / bulk scraping against `robots.txt` | Out of product scope |

---

## Boundaries

- **Emit, don’t own the archive** — `repositories` produces a **content stream**; `corpus` (and others) decide storage, review, and BagIt.  
- **One schema out** — consumers read [content_stream_template.md](content_stream_template.md); they must not branch on SciELO vs EPMC wire formats.  
- **Declarative-first** — prefer profiles + pilots; Python only for new *capability classes* (see [strategy.md](strategy.md)).  
- Per-repo **query schemas** + simple-query unification: [query_schemas.md](query_schemas.md).  
- Optional install extra `[repositories]` if heavy deps appear.

---

## Docs

- **Content stream (MediaWiki templates):** [content_stream_template.md](content_stream_template.md) · sources in [`templates/mediawiki/`](../../../semantic_corpus/repositories/templates/mediawiki/)  
- **DSpace discover / filter syntax** (CONICET exemplar; reusable IR class): [dspace_syntax.md](dspace_syntax.md)  
- **Strategy** (declarative engine, pygetpapers succession, HTTP states, timing): [strategy.md](strategy.md)  
- **Three target examples** (EPMC, CONICET, Shodhganga): [target_examples.md](target_examples.md)  
- **Declarative controls** for those three: [declarative_controls.md](declarative_controls.md)  
- **Query schemas** (capability classes A–E): [query_schemas.md](query_schemas.md)  
- **Team demo** (EPMC limit-2 CLI): [epmc_declarative_demo.md](epmc_declarative_demo.md)  
- **Module docs** (source lists): [`semantic_corpus/repositories/docs/`](../../../semantic_corpus/repositories/docs/) — [latin_america.md](../../../semantic_corpus/repositories/docs/latin_america.md), [south_asia.md](../../../semantic_corpus/repositories/docs/south_asia.md)  
- **Transport / schema** (cross-module): [transport_format.md](../../transport_format.md)

---

## JOSS claim (draft)

**One-liner:** A declarative, open toolkit that downloads, parses, and semantifies literature from heterogeneous open repositories and emits a repository-independent content stream for personal corpora and downstream analysis—intended to succeed pygetpapers, with Europe PMC available as a first-class backend option.

**Illustrative examples (paper):** at least one API-friendly source (Europe PMC) and one or two Global South / IR-style sources under scoped `limit` pilots, showing the same stream schema for all.
