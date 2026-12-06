# Proposal draft — MDPI *Metrics* (content metrics on Global South OA)

**Date:** 2026-12-06  
**Journal:** [Metrics](https://www.mdpi.com/journal/metrics) (MDPI) · ISSN 3042-5042  
**Stack:** `repositories` + `corpus` + `phrases_kg` (**content** metrics only — **no** citation analysis, **no** patents)  
**Definition:** [content_metrics.md](content_metrics.md)

---

## Team summary (read this first)

**What we are proposing.** A *Metrics* paper on **content-metrics** for **Global South OA** literature: open software that harvests a *small, bounded* set of documents from India/LatAm repositories, turns them into sectioned `indexed_text`, extracts **phrases/terms**, and reports indicators such as phrase coverage, shared vs source-specific vocabulary, and bipartite document–term structure. Not citation rankings; not patents.

**Why it fits the journal.** *Metrics* already publishes content/topic/semantic work (e.g. Galli et al. BERTopic screening; Colangelo et al. topic diversity; Edmond comparative corpora). Our paper uses that family of indicators on **GS repository corpora**, with reproducibility and access ethics as first-class claims.

**Three external OA papers we especially lean on** (highlighted below):

| Highlight | Why useful for us |
|-----------|-------------------|
| [Ekren et al. — Resilience content mapping](https://www.mdpi.com/2071-1050/16/23/10333) (*Sustainability*) | Large-corpus **text/content networks** across disciplines — shows content mapping as a legitimate metrics outcome |
| [Banerjee & Pan — Colonial legacies / linguistic inclusion, Global South HE](https://doi.org/10.1109/ACCESS.2024.3447894) (*IEEE Access*) | **GS framing** + BERTopic/co-word on literature themes (content, not citations) |
| [Database — keyphrase extraction / ontology validation](https://academic.oup.com/database/article/doi/10.1093/database/baae093/7780645) ([doi:10.1093/database/baae093](https://doi.org/10.1093/database/baae093)) | **RAKE/YAKE-class** keyphrase methods + ontology/CV grounding — methods cousins for `phrases_kg` |

**In / out (one glance).** In: India + LatAm OA pilots; phrase inventories; bipartite graphs; deployable open tools. Out: IF/h-index; patent landscaping; world-corpus claims; chatbot product paper.

**Pitch (one sentence).** An open, small-pilot pipeline (`repositories` → `corpus` → `phrases_kg`) for phrase-level content metrics on Global South OA literature.

---

## Draft email to the editor (title + abstract + scope)

**Subject:** Planned submission — title, abstract, and scope fit (Global South OA content metrics)

Dear Editor,

Thank you for confirming that our direction appears fitted to *Metrics*. As requested, here are a working **title** and **abstract**, plus a short note on **why the work sits in journal scope**.

### Scope note for the editor

*Metrics* aims to advance quantitative and methodological work in informetrics and related fields, including novel, reproducible approaches to measuring research and scholarly communication. Our planned paper addresses **content-metrics**—indicators derived from what documents *say* (terms, phrases, topical structure, language mix)—rather than citation counts, usage/altmetrics, or patents. That emphasis is already visible in the journal’s content-facing articles (topic modelling for screening and diversity; comparative corpus analysis; semantic metrics on abstracts). We extend the same indicator class to a setting that remains under-served: **open-access literature held in Global South institutional and regional repositories**, analysed via an open, scoped software pipeline rather than a commercial world index.

We therefore see a clear fit with the journal’s interest in **novel methodologies**, **reproducible quantitative studies**, and **research evaluation / science mapping** when the object of measurement is textual content. The contribution is not another citation ranking of GS countries, but a practical pathway—from limited repository harvest to local corpora to phrase-level and bipartite content indicators—that interest groups can deploy and audit. Illustrative cases (India and Latin America) document access realities and report content metrics under fixed pilots; citation and patent analysis remain explicitly out of scope.

### Working title

**Content metrics for Global South open-access literature: an open, deployable pipeline from repository harvest to phrase-level knowledge graphs**

### Abstract

Bibliometric practice still under-represents research circulating primarily in Global South open-access repositories, theses banks, and regional journal platforms. We present an open software framework that supports **content-based** metrics—centred on term and phrase extraction and bipartite document–term structures—rather than citation counts or patent analysis. The pipeline links three modules: **`repositories`** (declarative, limited harvest from heterogeneous OA sources), **`corpus`** (local, reviewable collections and sectioned `indexed_text`), and **`phrases_kg`** (phrase inventories and lightweight knowledge graphs). We emphasise **scoping and ease of deployment**: small, reproducible pilots that interest groups can run with open tools, without requiring a comprehensive world corpus or cloud large-language-model services. Illustrative cases draw on **Latin American** institutional and regional OA sources and **Indian** thesis-oriented repositories, documenting access realities (API vs HTML IR) and content metrics such as phrase coverage, document–term connectivity, and topical concentration within a bounded query. The contribution is a practical, content-first metrics pathway for making Global South OA scholarship more visible and analysable at local and project scale.

We look forward to your closer examination of this plan.

With kind regards,  
[PMR + collaborators]

---

## Internal proposal detail (for authors)

### Aim

Show that **content metrics** on **OA full text / captions / theses** from **GS repositories** can be produced with **open software** (`repositories` → `corpus` → `phrases_kg`), prioritising **local corpora**, **transparency**, and **deployability** over exhaustive coverage.

### In scope

| Theme | Approach |
|-------|----------|
| GS coverage | Illustrative India + LatAm sources (e.g. CONICET / SciELO–Redalyc class; Shodhganga or similar ETD **only if access-ethical**); not a census of all GS repos |
| Content metrics | Term/phrase inventories; bipartite term↔document (or caption) graphs; simple concentration / overlap indicators |
| Software claim | Open pipeline; declarative pilots; offline-friendly local packs |
| Framing | Scoping, limits, honest degraded boolean/date modes |

### Out of scope

- Citation analysis, impact factors, altmetrics as primary results  
- Patent analysis (if citing Fatimi et al. 2026 [doi:10.3390/metrics3040029](https://doi.org/10.3390/metrics3040029), cite only as journal/GS-descriptive precedent, not methods)  
- Comprehensive GS repository survey  
- Chatbot / encyclopedia product papers (may be mentioned as future consumers of the same artefacts)  
- Dependence on commercial online LLMs for core metrics  

---

## MDPI *Metrics* articles that inform our thinking

These three papers are the primary journal-internal anchors for methods affinity and paper shape (prefer DOI or correct ISSN path `3042-5042`).

| # | Article | Link | Why it informs us |
|---|---------|------|-------------------|
| 1 | **Galli, Cusano, Meleti, Donos & Calciolari** — *Topic Modeling for Faster Literature Screening Using Transformer-Based Embeddings* | [mdpi.com/3042-5042/1/1/2](https://www.mdpi.com/3042-5042/1/1/2) · [doi:10.3390/metrics1010002](https://doi.org/10.3390/metrics1010002) | BERTopic / transformer embeddings on literature titles as **content-derived** operational metrics (screening workload). *(Author note: lead author is **Carlo Galli**, not Colangelo.)* |
| 2 | **Colangelo, Guizzardi & Galli** — *Topic Modeling as a Tool to Identify Research Diversity: A Study Across Dental Disciplines* | [doi:10.3390/metrics1010003](https://doi.org/10.3390/metrics1010003) · [mdpi.com/3042-5042/1/1/3](https://www.mdpi.com/3042-5042/1/1/3) | Uses **BERTopic** + Shannon entropy as **content-metrics** of topical diversity across discipline corpora (PubMed titles) |
| 3 | **Edmond** — *A Comparative Corpus Study of Epistemic Culture and Discourse in Computer Science, the Humanities, and the Digital Humanities* | [mdpi.com/3042-5042/3/3/19](https://www.mdpi.com/3042-5042/3/3/19) · [doi:10.3390/metrics3030019](https://doi.org/10.3390/metrics3030019) | **Excellent template**: compares corpora/sources and analyses **extracted terms/discourse** across collections — closest structural model for our multi-repo GS comparison |

**Use in our paper:** cite (1)–(2) for *Metrics*-accepted content/topic metrics from text; treat (3) as the **narrative/methods template** (compare sources → extract terms → interpret differences), adapted to `repositories` → `corpus` → `phrases_kg` on GS OA rather than CS/humanities abstract corpora.

### Highlighted OA articles (team pick — cite in related work)

| Article | Link | Use in our paper |
|---------|------|------------------|
| **Ekren, Tomasso & Villagran** — *Resilience as a Concept for Convergence… AI-Augmented Mapping of 50 Years of Resilience Research* (*Sustainability* 2024) | [mdpi.com/2071-1050/16/23/10333](https://www.mdpi.com/2071-1050/16/23/10333) · [doi:10.3390/su162310333](https://doi.org/10.3390/su162310333) | **Useful template** for large-corpus **content/concept mapping** as the metric outcome (text mining / Leximancer-style networks) — cite for “content networks from abstracts,” then contrast our GS-repo + phrase/bipartite path |
| **Banerjee & Pan** — *From Colonial Legacies to Linguistic Inclusion: A BERTopic Enhanced Bibliometric Insight Into Global South Higher Education* (*IEEE Access* 2024) | [doi:10.1109/ACCESS.2024.3447894](https://doi.org/10.1109/ACCESS.2024.3447894) | **GS + linguistic inclusion** framing; BERTopic / co-word on themes — closest external peer for *Global South content themes*; we differ by repository harvest + local corpora + phrase inventories |
| **Database (OUP)** — *Automated annotation of scientific texts for ML-based keyphrase extraction and validation* (2024) | [OUP article](https://academic.oup.com/database/article/doi/10.1093/database/baae093/7780645) · [doi:10.1093/database/baae093](https://doi.org/10.1093/database/baae093) | **RAKE/YAKE-class** keyphrase extraction + **ontology / controlled-vocabulary** validation — methods affinity for `phrases_kg` (lightweight extractors + optional vocab grounding) |

### Further recent OA articles on the same theme (content-metrics)

Selected for **text/corpus/topic/term indicators** (not citation counts as the primary claim). Prefer DOI links.

| # | Article | DOI / OA link | Content-metrics relevance |
|---|---------|---------------|---------------------------|
| 1 | **Giovannacci et al.** — role-aware semantic metrics on abstracts (*Metrics*, 2026) | [10.3390/metrics3030020](https://doi.org/10.3390/metrics3030020) | Explicit **semantic metrics** on abstract rhetorical structure |
| 2 | **Ziemer** — HOTGAME content corpus (*Metrics*, 2025) | [10.3390/metrics2020008](https://doi.org/10.3390/metrics2020008) | **Content corpus** + content-based quantitative validation |
| 3 | **Chumachenko** — hot topic dynamics (*PLOS One*, 2025) | [10.1371/journal.pone.0327793](https://doi.org/10.1371/journal.pone.0327793) | **NVI / concept-network** metrics of semantic change |
| 4 | **Zheng et al.** — BERTopic theme evolution, AI (*PLOS One*, 2025) | [10.1371/journal.pone.0324933](https://doi.org/10.1371/journal.pone.0324933) | BERTopic + **keyword co-occurrence** paths |
| 5 | **Kim, Kogler & Maliphol** — interdisciplinary emergence + BERTopic (*HSS Comms*, 2024) | [10.1057/s41599-024-03044-y](https://doi.org/10.1057/s41599-024-03044-y) | Embedded topics for **content-defined** emergence |
| 6 | **Madrid-García et al.** — rheumatology BERTopic (*Ther. Adv. Musculoskelet. Dis.*, 2024) | [10.1177/1759720X241308037](https://doi.org/10.1177/1759720X241308037) | Large abstract corpus → topics + **hot/cold content trends** |
| 7 | **Sharma et al.** — lexicometric short-selling map (*Int. J. Financial Stud.*, 2025) | [10.3390/ijfs13030135](https://doi.org/10.3390/ijfs13030135) | **Lexicometrics** (IRAMUTEQ) as content map |

**Honourable mentions:** CoastTerm ([arXiv:2406.09128](https://arxiv.org/abs/2406.09128)); ISSI 2025 lexical-semantic diversity ([10.51408/issi2025_101](https://doi.org/10.51408/issi2025_101)); Industry 5.0 co-word + BERTopic ([10.1007/s43621-025-01252-3](https://doi.org/10.1007/s43621-025-01252-3)).

**Takeaway:** Recent OA literature already treats topics, terms, lexicometrics, and semantic similarity as metrics. Our niche: **GS repository harvest → local `indexed_text` → phrase/bipartite indicators** with an open, scoped pipeline.

---

## Similar research (for positioning)

### A. Content / text mining on LatAm OA platforms

| Work | Relevance |
|------|-----------|
| SciELO engineering journals — keyword co-occurrence + Louvain thematic clusters (UNAL thesis/repo work on SciELO Ingeniería, 2015–2024 corpus) | Same **platform class** (SciELO); thematic structure from text/keywords — your edge is **open pipeline + local corpora + phrase/KG**, not one-off analysis |
| Brazilian Information Science literature mining text-mining papers via Brapci/SciELO (Redalyc-hosted article) | Meta-perspective on **scientific text mining in GS**; good related-work citation |
| Lexicometric / text mining of Spanish research-group outputs (e.g. Innovaciencia / ScienTi GrupLAC studies) | Local corpus + thematic extraction; expert validation of phrases — align with your “interest group as librarian” |
| Linguistic frameworks on Spanish OA articles (e.g. UNdeC corpus from Scholar/Redalyc/SciELO/Scopus) | Small, curated university corpora; RST/IMRD — contrast with your **deployable multi-repo harvest** |

### B. India / ETD content & structure (use carefully)

| Work | Relevance |
|------|-----------|
| LDA topic modelling on **Shodhganga thesis titles** (ETD2023 “Growth and Utilisation…”) | Content metrics on Indian ETDs — usually **titles/metadata**, not full-text pilots; you can contrast **phrase metrics on sectioned full text** *if* access-ethical |
| Ontologies / semantic search proposals for Shodhganga LIS theses | Knowledge organisation of GS theses; your **bipartite phrase–document graphs** are lighter and more deployable |
| ETD knowledge-graph pipelines (e.g. XML→JSON→RDF for theses) | Same destination family (KG) — your claim is **phrase-first, open, laptop-scale**, not full RDF LOD |

### C. Phrase / multiword term extraction (methods affinity)

| Work | Relevance |
|------|-----------|
| Arabic / Maghreb **multiword term** and keyphrase extraction (C-value / NC-value / NLC-value lines; KP-USE etc.) | Direct methods cousins for `phrases_kg`; cite as algorithm family, not GS repository harvest |
| Classic YAKE / TF-IDF / C-value / RAKE literature | Underpins lightweight Goal-1 extractors; see also highlighted [Database bae093](https://doi.org/10.1093/database/baae093) (RAKE/YAKE + ontology validation) |

### D. What is scarce (your niche)

Few papers combine **(1)** multi-source **GS repository harvest**, **(2)** **local reproducible corpora**, and **(3)** **phrase → bipartite content metrics**, with an explicit **non-comprehensive / deployability** claim. Most LatAm work is one platform or one university; most Shodhganga metrics work is usage/titles or ontology, not open end-to-end content metrics software.

---

## Suggestions to enhance the proposal

1. **Lead with Edmond (3/3/19) as template** — structure Results as comparative corpora (GS sources) + extracted phrases/terms; cite Galli 1010002 and Colangelo 1010003 for BERTopic/content-metrics precedent in *Metrics*.  
2. **Correct the Morocco anchor** — Either drop Fatimi 2026 from “phrase methods,” or cite it only as a *Metrics* GS descriptive case study. Add 2–3 phrase/text-mining citations (Arabic MWT and/or LatAm SciELO keyword networks).  
3. **Name 2–3 illustrative sources explicitly** in the abstract (e.g. CONICET or SciELO/Redalyc class + one Indian OA/ETD path with access caveat) so the editor sees India + LatAm clearly.  
4. **Define 4–5 content metrics up front** (not only “we extract phrases”): e.g. phrase inventory size; % phrases shared across sources; bipartite degree of top terms; language mix; harvest success rate under fixed `limit`.  
5. **One climate/sustainability topical query** as the running example (fits semanticClimate + GS decision-support narrative) — keeps the pilot bounded.  
6. **Multilingual honesty** — Spanish/Portuguese/English (and Hindi titles if ETD) as a metrics dimension, not an afterthought.  
7. **Access ethics paragraph** — especially Shodhganga (`robots.txt`, no bulk HOWTO); strengthens *Metrics*-style transparency.  
8. **Reproducibility package** — tagged software release + pilot YAML + small fixture corpus; mirrors Fatimi’s “reproducible baseline” ethos without patents.  
9. **Optional thin comparison** — same query on Europe PMC vs one GS IR to show **coverage complementarity**, still without citation metrics.  
10. **Defer chatbot/encyclopedia** to one sentence of future work so the paper stays three-module tight.  

### Illustrative metrics (examples)

1. **Harvest feasibility** — hits retrieved under a fixed query/`limit`; formats obtained; failure modes (403, no API).  
2. **Corpus composition** — docs by source, language, material type (article vs thesis).  
3. **Phrase layer** — size of term set; shared vs source-specific phrases; optional caption-only pilots (IPCC-style method transferable to GS full text).  
4. **Graph layer** — bipartite density / component counts; terms linking across GS sources.  
5. **Deployment cost** — steps to reproduce a pilot on a laptop (qualitative + light timing).

### Narrative arc (paper sketch)

1. Problem: GS OA content invisible to citation-centric metrics.  
2. Related work: *Metrics* precedents (Galli; Colangelo; Edmond template); highlight Ekren (content networks), Banerjee & Pan (GS BERTopic), Database bae093 (RAKE/YAKE + ontology); Fatimi only as GS descriptive journal exemplar.  
3. Framework: three modules + `indexed_text` hand-off.  
4. Methods: query pilots on selected India/LatAm endpoints; phrase/KG extraction (Edmond-style multi-corpus comparison).  
5. Results: small corpora + content metrics tables/figures (shared vs source-specific terms).  
6. Discussion: scoping vs comprehensiveness; access ethics (e.g. Shodhganga `robots.txt`); transferability.  
7. Conclusion: open pathway for local GS content metrics.

### Authoring notes

- Keep claims **illustrative**, not “we cover Global South research.”  
- Prefer sources with **clear OA reuse** and polite access; document limits.  
- Software availability: point to `semantic_corpus` (and related open tools) with version/tag at submission.  
- Co-authors: align with module owners (repositories / corpus / phrases_kg) as appropriate.

---

## One-sentence pitch

**An open, small-pilot framework (`repositories` + `corpus` + `phrases_kg`) for content-based metrics—especially phrases and document–term graphs—on Global South OA literature from Indian and Latin American repositories, without citation or patent analysis.**
