# Content-metrics — definition, our stack, MDPI *Metrics* examples

**Date:** 2026-12-06  
**Related:** [gs_content_proposal.md](gs_content_proposal.md) · [transport_format.md](../transport_format.md) · [`indexed_text`](../../semantic_corpus/corpus/docs/indexed_text.md) · [JOSS series strategy](../joss_series_strategy.md)

---

## 1. Definition

**Content-metrics** are quantitative indicators derived from the **textual (and structured textual) substance** of documents—terms, phrases, sections, captions, topics, languages, discourse roles—rather than from **relational or transactional** signals such as citation counts, co-authorship networks, patent families, downloads, or altmetric attention.

| Family | What is measured | Typical inputs |
|--------|------------------|----------------|
| **Citation / link metrics** | Impact via references, networks | Cited-by graphs, bibliographic coupling |
| **Usage / altmetrics** | Attention, access events | Downloads, tweets, news |
| **Patentometrics** | Invention filings / families | Patent DBs |
| **Content-metrics** *(this term)* | What the documents *say* and how that content is organised | Full text, abstracts, titles, captions, keywords, sectioned blocks |

**Working definition (one sentence):**  
*Content-metrics quantify patterns in document content (phrases, topics, structure, language) over a defined corpus, without requiring citation or patent graphs.*

They sit naturally inside **informetrics / scientometrics** when the aim is to **map or evaluate research themes and coverage**, but they are a distinct indicator class from impact-factor-style evaluation.

### What counts as a content-metric (examples)

- Size and growth of a **phrase / term inventory** over a local corpus  
- **Phrase coverage** — fraction of docs containing a term; shared vs source-specific phrases  
- **Document–term** (or caption–term) **bipartite** connectivity / centrality  
- **Topical concentration** — entropy or cluster sizes from phrase co-occurrence or topic models  
- **Structural content** — density of `text_block` kinds (paragraph vs figcaption); section presence  
- **Language / multilingual mix** within the harvested set  
- **Harvest–content feasibility** — docs successfully turned into `indexed_text` under a fixed query/`limit` (process metric tied to content readiness)

### What we explicitly exclude from “content-metrics” here

- Citation counts, h-index, journal IF  
- Patent landscaping  
- Pure usage/altmetrics as the primary claim  

---

## 2. Relation to our tools and strategy

### Pipeline that produces content-metrics

```text
repositories  →  hits + OA bytes/metadata
      ↓
corpus / legacy  →  indexed_text  (text_blocks + ids + metadata)
      ↓
phrases_kg  →  term_set + knowledge_graph  →  content-metrics tables/figures
```

| Module | Role for content-metrics |
|--------|--------------------------|
| **`repositories`** | Selects **which** OA content enters the local corpus (GS IR / regional platforms; scoped pilots) |
| **`corpus`** (+ `legacy`) | Turns files into measurable units: **`indexed_text`** / `text_block`s (not opaque PDFs) |
| **`phrases_kg`** | Computes **term/phrase** layers and **bipartite** structures — primary metric engine |
| **Transport** | JSON / optional MediaWiki carriage of the same logical types ([transport_format.md](../transport_format.md)) |
| **chatbot / encyclopedia** | *Consumers* of content artefacts; not required for a Metrics paper |

### Strategy alignment

| Strategy theme | Content-metrics fit |
|----------------|---------------------|
| **Global South OA** | Measure themes *inside* India/LatAm repository content, not only presence in Web of Science |
| **Local corpora** | Metrics are defined on a **bounded, reviewable** collection — not a world index |
| **Scoping & deployability** | Small `limit` pilots; open software; offline-capable; no cloud LLM required for core indicators |
| **JOSS module series** | Software papers own tools; *Metrics* paper owns **indicator design + empirical GS cases** on those tools |
| **Interest-group as librarian** | Groups curate a pack, then read content-metrics they can explain (phrases/graphs), not black-box rankings |

**Differentiation:** Many bibliometric studies stop at **titles/keywords from WoS/Scopus**. Our strategy emphasises **repository-native OA full text (or captions)** → sectioned blocks → **phrase-level** metrics with an open pipeline.

---

## 3. Examples from MDPI *Metrics*

Prefer **DOI links** (`https://doi.org/10.3390/metrics…`) — they resolve more reliably than volume/issue paths (earlier links used the wrong ISSN segment `3042-5040` instead of `3042-5042`, or pointed at the journal home page).

Journal aims: [Aims & Scope](https://www.mdpi.com/journal/metrics/about) · ISSN 3042-5042. Scope lists bibliometrics, scientometrics, informetrics, webometrics, patentometrics, altmetrics, research evaluation, emerging technologies. Content-metrics are **not** a named bullet, but several articles measure **text/corpus/semantics**.

### Closer to content-metrics (text / corpus / semantics)

| Article | DOI | Why it is an example |
|---------|-----|----------------------|
| Galli, Cusano, Meleti, Donos & Calciolari — Topic modeling for literature screening | [10.3390/metrics1010002](https://doi.org/10.3390/metrics1010002) · [1/1/2](https://www.mdpi.com/3042-5042/1/1/2) | BERTopic on **titles**; content-derived topics as operational metrics |
| Colangelo, Guizzardi & Galli — Topic modeling & research diversity (dentistry) | [10.3390/metrics1010003](https://doi.org/10.3390/metrics1010003) | BERTopic + Shannon entropy as diversity metrics from PubMed **title** corpora |
| Giovannacci et al. — Role-aware semantic metrics on abstracts | [10.3390/metrics3030020](https://doi.org/10.3390/metrics3030020) | Explicit **semantic metrics** on abstract organization |
| Edmond — Comparative corpus study (CS / humanities / DH) | [10.3390/metrics3030019](https://doi.org/10.3390/metrics3030019) · [3/3/19](https://www.mdpi.com/3042-5042/3/3/19) | **Template:** compare corpora and analyse **extracted terms**/discourse across collections |
| Ziemer — HOTGAME music corpus | [10.3390/metrics2020008](https://doi.org/10.3390/metrics2020008) | Builds a **content corpus** for quantitative content-based analysis |
| Ali et al. — AI–education bibliometrics + inductive content analysis | [10.3390/metrics2040023](https://doi.org/10.3390/metrics2040023) | Mixes bibliometrics with **inductive content analysis** |

### Content-adjacent (keyword / thematic mapping)

| Article | DOI | Why relevant |
|---------|-----|----------------|
| Arsalan et al. — ML/AI for research-impact science mapping | [10.3390/metrics2020005](https://doi.org/10.3390/metrics2020005) | BERTopic on textual topical structure (+ citation/bibliometric layers) |
| Other SciMAT / keyword co-occurrence papers in *Metrics* | [journal TOC](https://www.mdpi.com/journal/metrics) | Author keywords as content proxies — contrast with phrase-from-full-text |

### External OA highlights (team pick — see proposal)

| Article | Link | Why |
|---------|------|-----|
| Ekren et al. — Resilience content mapping | [10.3390/su162310333](https://doi.org/10.3390/su162310333) · [MDPI](https://www.mdpi.com/2071-1050/16/23/10333) | Large-corpus **content/concept networks** |
| Banerjee & Pan — Colonial legacies / GS higher education | [10.1109/ACCESS.2024.3447894](https://doi.org/10.1109/ACCESS.2024.3447894) | **GS** framing + BERTopic / co-word themes |
| Database — keyphrase extraction + ontology validation | [10.1093/database/baae093](https://doi.org/10.1093/database/baae093) · [OUP](https://academic.oup.com/database/article/doi/10.1093/database/baae093/7780645) | **RAKE/YAKE-class** extractors + ontology/CV grounding |

Full list and editor text: [gs_content_proposal.md](gs_content_proposal.md).

### Not publication content-metrics (cite carefully)

| Article | DOI | Note |
|---------|-----|------|
| Fatimi et al. — Patent analysis, Moroccan universities | [10.3390/metrics3040029](https://doi.org/10.3390/metrics3040029) | **Patentometrics** / GS descriptive case — **not** OA full-text content metrics |

### Gap relative to *Metrics* so far

Much *Metrics* content work uses **PubMed/Scopus titles–abstracts–keywords** or specialised corpora (e.g. HOTGAME). Rare: **GS institutional/regional OA harvest → local corpora → phrase/bipartite content-metrics**. See [gs_content_proposal.md](gs_content_proposal.md).

---

## 4. One sentence

**Content-metrics measure what OA documents say (phrases, structure, topics, language) over a local corpus; our `repositories` + `corpus` + `phrases_kg` stack is built to compute them for Global South sources, in a journal that already publishes topic/semantic/corpus studies but rarely GS-repository full-text phrase pipelines.**
