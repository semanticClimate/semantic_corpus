# Proposed publications — tree

**Date:** 2026-12-09  
**Series co-author (all papers):** Peter Murray-Rust (PMR) helps author each; **additional co-authors** per paper (module contributors, case-study partners).  
**Related:** [joss_series_strategy.md](../joss_series_strategy.md) · [modules/README.md](../modules/README.md) · [metrics/](../metrics/)

**Slack:** short blurbs from each leaf README may be posted when a paper enters active drafting.

```text
docs/publications/
├── README.md                 ← this index (tree + phases)
├── 01_metrics/               ← Metrics journal (overview)     Phase 1 · Lead: Renu Kumari
├── 02_repositories/          ← JOSS                           Phase 1 · Lead: Larisa Beni
├── 03_phrases_kg/            ← JOSS                           Phase 1 · Lead: Neel Kumar
├── 04_chatbot/               ← JOSS                           Phase 1 · Leads: Aleena + Anusha (?)
├── 05_corpus/                ← JOSS                           Phase 2 · Lead: TBD
└── 06_encyclopedia/          ← JOSS                           Phase 2 · Lead: TBD
```

---

## Phase 1 — active / near-term

| # | Folder | Venue | Working title (draft) | Lead | Notes |
|---|--------|-------|----------------------|------|-------|
| 1 | [01_metrics/](01_metrics/) | **MDPI *Metrics*** | Overview of **semantic_corpus** + framework for **document processing** / hypothesis-free content metrics | **Renu Kumari** | Not JOSS; journal methods/overview. Drafts: [../metrics/](../metrics/) |
| 2 | [02_repositories/](02_repositories/) | **JOSS** | Declarative download, cleaning, and structuring of remote literature; content stream | **Larisa Beni** | Succeeds pygetpapers; EPMC option. [modules/repositories/](../modules/repositories/) |
| 3 | [03_phrases_kg/](03_phrases_kg/) | **JOSS** | Keyphrase extraction, location in paragraphs/blocks, knowledge graph | **Neel Kumar** | YAKE/RAKE/KeyBERT as pluggable backends. [modules/phrases_kg/](../modules/phrases_kg/) |
| 4 | [04_chatbot/](04_chatbot/) | **JOSS** | Chat / RAG / export over corpus contracts | **Aleena** + **Anusha** *(confirm)* | ClimateInsight-related work as applicable |

## Phase 2 — later

| # | Folder | Venue | Working title (draft) | Lead | Notes |
|---|--------|-------|----------------------|------|-------|
| 5 | [05_corpus/](05_corpus/) | **JOSS** | Personal scholarly corpora: BagIt, ingest, semantify, incremental update | **TBD** *(was often Renu + PMR in earlier plans — confirm for Phase 2)* | Substrate paper deferred; contracts still develop in-repo. [modules/corpus/](../modules/corpus/) |
| 6 | [06_encyclopedia/](06_encyclopedia/) | **JOSS** | Encyclopedic enrichment / term → page resolve | **TBD** | After phrase/`term_set` hand-off is stable |

---

## Authorship pattern

| Role | Who |
|------|-----|
| **Lead** | Owns scope, demos, first draft, JOSS/Metrics correspondence with PMR |
| **Series co-author** | **Peter Murray-Rust** on every paper |
| **Additional authors** | Module contributors, internship cohort, domain partners — listed per paper when drafting |

---

## Dependency sketch (not strict submission order)

```text
                    ┌─────────────┐
                    │ 01 metrics  │  ← overview / content-metrics frame (*Metrics*)
                    └──────┬──────┘
           ┌───────────────┼───────────────┐
           ▼               ▼               ▼
   ┌───────────────┐ ┌─────────────┐ ┌────────────┐
   │ 02 repositories│ │ 03 phrases_kg│ │ 04 chatbot │
   └───────┬───────┘ └──────┬──────┘ └─────┬──────┘
           │                │              │
           └────────┬───────┴──────┬───────┘
                    ▼              ▼
            ┌────────────┐  ┌────────────────┐
            │ 05 corpus  │  │ 06 encyclopedia│   Phase 2
            └────────────┘  └────────────────┘
```

Phase 1 JOSS papers should remain **standalone** (consume contracts without waiting for the corpus JOSS paper). Phase 2 locks the substrate / encyclopedia stories.

---

## Open decisions

- Confirm **chatbot** co-leads (Aleena + Anusha).  
- Name **corpus** and **encyclopedia** leads for Phase 2.  
- Metrics paper title: overview-of-project vs hypothesis-free demos — see [metrics/gs_content_proposal.md](../metrics/gs_content_proposal.md).
