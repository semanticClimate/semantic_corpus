# Proposal draft — MDPI *Metrics* (hypothesis-free content metrics)

**Date:** 2026-12-06 · **Revised:** 2026-12-07  
**Journal:** [Metrics](https://www.mdpi.com/journal/metrics) (MDPI) · ISSN 3042-5042  
**Stack:** `repositories` + `corpus` + `phrases_kg` (**content** metrics only — **no** citation analysis, **no** patents)  
**Definition:** [content_metrics.md](content_metrics.md)

---

## Team summary (read this first)

**What we are proposing.** A *Metrics* methods/software paper on **simple, hypothesis-free content-metrics**: open tools that turn a *small, bounded* document set into sectioned `indexed_text`, extract terms/phrases, and report **descriptive counts and ratios**—e.g. relative occurrence of scientific terms, or the rate of non-dominant-language words in texts on the same subject. Not citation rankings; not patents; not geopolitical case studies.

**Why it fits the journal.** *Metrics* already publishes content/topic/semantic work (Galli et al.; Colangelo et al.; Edmond comparative corpora). We stay in that family but keep **indicators boring on purpose**: reproducible tables that exercise the pipeline without inviting long interpretive debate.

**In / out (one glance).** In: fixed small pilots; term/phrase frequencies; language-token mix; shared vs unique terms across two slices; open software. Out: impact factors; patents; causal/policy claims; “Global South vs North” framing as an example design.

**Not competitors:** YAKE / RAKE / KeyBERT / [pke](https://github.com/boudinfl/pke) / FlashText / spaCy PhraseMatcher are **pluggable extractors** our pipeline can wrap—not alternatives to replace. VOSviewer / bibliometrix / SciMAT are **complementary** map viewers (different job).

**Pitch (one sentence).** An open, small-pilot pipeline (`repositories` → `corpus` → `phrases_kg`) that reports hypothesis-free content indicators—term rates, language mix, overlap—on bounded OA corpora.

---

## Draft email to the editor (title + abstract + scope)

**Subject:** Planned submission — title, abstract, and scope fit (hypothesis-free content metrics)

Dear Editor,

Thank you for confirming that our direction appears fitted to *Metrics*. As requested, here are a working **title** and **abstract**, plus a short note on **why the work sits in journal scope**.

### Scope note for the editor

*Metrics* aims to advance quantitative and methodological work in informetrics, including novel, reproducible approaches to measuring research and scholarly communication. Our planned paper addresses **content-metrics**—indicators derived from what documents *say* (terms, phrases, language tokens)—rather than citation counts, usage/altmetrics, or patents. That emphasis is already visible in the journal’s content-facing articles (topic modelling; comparative corpus analysis; semantic metrics on abstracts).

We deliberately choose **hypothesis-free, descriptive indicators**: relative frequencies of scientific terms within a fixed subject query; rates of foreign-language (non-dominant) words in the same subject slice; simple overlap of extracted phrases across two small collections. The contribution is an open, scoped software pathway—harvest → local `indexed_text` → phrase/term tables—with **illustrative pilots sized to demonstrate the tools**, not to settle substantive debates about regions, equity, or research quality. Citation and patent analysis remain out of scope.

### Working title

**Hypothesis-free content metrics from open literature: term rates, language mix, and phrase overlap with a deployable harvest-to-phrase pipeline**

### Abstract

Many informetric studies emphasise citation or attention indicators. We present an open software framework for **content-based** metrics that stay deliberately simple and descriptive: relative occurrence of scientific terms, frequency of foreign-language words within a single-subject corpus, and phrase overlap between small document slices. The pipeline links three modules: **`repositories`** (declarative, limited harvest from open sources), **`corpus`** (local collections and sectioned `indexed_text`), and **`phrases_kg`** (term/phrase inventories and lightweight document–term structures). Pilots use fixed queries and small `limit`s so results are reproducible on a laptop and serve as **software demonstrations** rather than hypothesis tests. We report tables such as term rates per thousand tokens, non-English token share, and Jaccard overlap of top phrases across two sources. The contribution is a practical, content-first metrics pathway that others can rerun and extend without requiring a world corpus or cloud large-language-model services.

```mermaid
flowchart TB
  Q["query"]
  DL["downloads"]
  SPEC["declarative parser specs\n(external)"]

  subgraph repos["repos"]
    EX["exemplars: SciELO · CONICET · IPCC"]
  end

  MWS["MWS — textblocks\n(papers · chapters · captions · paragraphs)"]

  WM["wikimedia\nWikipedia annotator"]
  CORP["corpus\nbrowse / human-filter"]
  PKG["phrases_kg"]
  KG["knowledge graph"]
  CB["chatbot"]

  Q --> repos
  DL --> repos
  SPEC -.-> repos
  repos --> MWS

  MWS --> WM
  WM -->|enriched| MWS

  MWS --> CORP
  MWS -->|phrases + components| PKG
  PKG --> KG
  KG --> CB
```

We look forward to your closer examination of this plan.

With kind regards,  
[PMR + collaborators]

---

## Suggested demo examples (exercise software; avoid long discussion)

Keep each pilot **small** (`limit` ~5–20), **one subject**, **pre-declared term lists or extractors**, and report **tables only**—no causal claims.

| # | Demo | What you measure | Why it stays short |
|---|------|------------------|--------------------|
| **A** | **Term rates on one EPMC query** | Relative frequency (e.g. per 1k tokens) of a fixed list of scientific terms (e.g. *temperature*, *precipitation*, *emission*) in `limit=10` OA full texts/abstracts | Same query → one table; no “which region is better” |
| **B** | **Foreign-language word share** | Share of tokens (or types) not in a dominant-language stop/lexicon—e.g. non-English tokens in English-majority abstracts on one subject, or Spanish share in a mixed SciELO slice | One ratio + histogram; language ID is descriptive |
| **C** | **Phrase overlap across two slices** | Top-*k* extracted phrases; Jaccard / shared count between (i) EPMC `limit=10` and (ii) a second small set (e.g. IPCC figure captions **or** a second query year-window) | Two lists + one overlap number |
| **D** | **Caption vs body term density** *(optional)* | For papers with figures: rate of selected terms in `figcaption` blocks vs `paragraph` blocks | Shows `indexed_text` block kinds; still one comparison |

**Prefer A+B+C** for the paper; add D only if space. Skip geopolitics, equity narratives, and “coverage of the literature” claims.

---

## Internal proposal detail (for authors)

### Aim

Show that **hypothesis-free content metrics** (term rates, language-token mix, phrase overlap) can be produced with **open software** (`repositories` → `corpus` → `phrases_kg`) on **bounded, reproducible** corpora.

### In scope

| Theme | Approach |
|-------|----------|
| Pilots | Fixed query + small `limit`; OA sources with clear reuse (e.g. Europe PMC; optional second source for overlap) |
| Content metrics | Relative term occurrence; foreign-language token/type share; shared vs unique phrases; optional caption vs body rates |
| Software claim | Open pipeline; declarative pilots; offline-friendly packs |
| Framing | Descriptive indicators; software demonstration; no hypothesis testing |

### Out of scope

- Citation analysis, impact factors, altmetrics as primary results  
- Patent analysis  
- Global South / Global North (or similar) as the **example design** or interpretive frame  
- Causal, policy, or quality rankings of countries/institutions  
- Chatbot / encyclopedia product papers (one sentence of future work at most)  
- Dependence on commercial online LLMs for core metrics  

---

## MDPI *Metrics* articles that inform our thinking

| # | Article | Link | Why it informs us |
|---|---------|------|-------------------|
| 1 | **Galli et al.** — topic modeling for literature screening | [doi:10.3390/metrics1010002](https://doi.org/10.3390/metrics1010002) | Content-derived operational metrics from text |
| 2 | **Colangelo, Guizzardi & Galli** — topic diversity (dentistry) | [doi:10.3390/metrics1010003](https://doi.org/10.3390/metrics1010003) | Topic/content indicators (we stay simpler: frequencies/overlap) |
| 3 | **Edmond** — comparative corpus study | [doi:10.3390/metrics3030019](https://doi.org/10.3390/metrics3030019) | Template: compare corpora via **extracted terms**—we keep the comparison thin (overlap table only) |

### Positioning vs related open-source tools

| Layer | Examples | Relation to us |
|-------|----------|----------------|
| **Keyphrase / content extraction** | YAKE, RAKE, KeyBERT, [pke](https://github.com/boudinfl/pke), FlashText, spaCy PhraseMatcher, lexicon matchers | **Wrappers / backends** for `phrases_kg` — we supply harvest, `indexed_text`, metrics tables, and optional bipartite structure around them. **Not competitors.** |
| **Science mapping UIs** | VOSviewer, bibliometrix/Biblioshiny, SciMAT, Gephi | **Complementary** — strong on citation/co-word **maps** from bibliographic exports; we do not aim to replace their visualisations |
| **Harvest / download** | pygetpapers, OA API clients | **Succession / reuse** — `repositories` is meant to succeed pygetpapers as the front-end; may call EPMC clients as options |

**Claim for related work:** the contribution is the **pipeline and hypothesis-free indicators**, not a new keyphrase algorithm. Cite extractors as interchangeable engines; cite map tools as adjacent but different products.

### Methods affinity (external)

| Article | Link | Use |
|---------|------|-----|
| **Ekren et al.** — resilience content mapping | [doi:10.3390/su162310333](https://doi.org/10.3390/su162310333) | Content/concept mapping as a metrics *outcome* (cite lightly; our demos are smaller) |
| **Database (OUP)** — keyphrase extraction + ontology validation | [doi:10.1093/database/baae093](https://doi.org/10.1093/database/baae093) | Precedent for RAKE/YAKE-class engines **inside** a larger workflow (same stance as our wrapper model) |

*(Previously highlighted Banerjee & Pan IEEE Access paper is **not** used as an example frame here—its GS/HE narrative is outside the revised scope.)*

### Further OA content-metrics cousins (optional cites)

Giovannacci et al. [metrics3030020](https://doi.org/10.3390/metrics3030020); Ziemer HOTGAME [metrics2020008](https://doi.org/10.3390/metrics2020008); Chumachenko [pone.0327793](https://doi.org/10.1371/journal.pone.0327793); Zheng et al. [pone.0324933](https://doi.org/10.1371/journal.pone.0324933).

---

## Illustrative metrics (paper tables)

1. **Term rate table** — fixed vocabulary × docs or × corpus (count, rate per 1k tokens).  
2. **Language mix** — dominant-language vs other token share (and optionally type share).  
3. **Phrase inventory** — size of extracted term set; top-*k* list.  
4. **Overlap** — shared / unique phrases between two slices (Jaccard or counts).  
5. **Pipeline sanity** — docs successfully turned into `indexed_text` under fixed `limit` (short process note, not a geopolitical result).

### Narrative arc (short)

1. Problem: content is measurable without citation graphs; simple indicators are under-used as software demos.  
2. Related work: *Metrics* content papers; keyphrase libraries as **pluggable engines**; map tools as complementary.  
3. Framework: three modules + `indexed_text` + extractor backends.  
4. Methods: pilots A–C.  
5. Results: three small tables/figures.  
6. Discussion: limits of descriptive metrics; reproducibility—not interpretation wars.  
7. Conclusion: open pathway for hypothesis-free content metrics.

### Authoring notes

- Prefer **display the software** over **argue a thesis**.  
- Pre-register the term list and `limit` in the paper.  
- Software availability: `semantic_corpus` version/tag at submission.  

---

## One-sentence pitch

**An open, small-pilot framework (`repositories` + `corpus` + `phrases_kg`) for hypothesis-free content metrics—scientific term rates, foreign-language word share, and phrase overlap—on bounded OA corpora, without citation or patent analysis.**

# Correspondence with MDPI

## 2026-12-08

Everyone - this is my letter to "Metrics". Please comment rapidly. 

Dear Mr. Sun 

I have discussed your offer with my colleagues (copied) and can offer you an abstract of what we would submit. I think it will be novel, useful, and easy to implement. The working title is "AMI " - the name of our mascot.

Title" AMI: an automatic, lightweight toolkit to generate descriptive metrics and scoping reviews. 

Abstract We imagine a Global South researcher venturing into a new field where they have little previous experience and knowledge. They want to find the scope of the field - is it feasible? Is there enough literature? They don't want to use AI as it may hallucinate or miss things. They want answers in minutes. They want to look beyond the bias of the Global North literature collections and commercial services. 

AMI is able to use Open repositories throughout the world such as CONICET, the National repository of Argentina or collections of theses (theses are underused and excellent for scoping reviews), It uses declarative templates so users can add new sources without having to edit the code base. The user selects the repositories they wish to visit. Our current list includes EuropePMC,  OpenAlex, CONICET, Redalyc and some theses. The user issues a boolean query which searches their repository list and returns a list of hits with metadata. They can then automatically download fulltext papers in a personal local browsable editable corpus. AMI uses Open source libraries such as scipaCy (ontological) or BERTopic (statistical with context) to extract significant phrases (terms). Using paragraph chunks from the corpus AMI creates a browsable bipartite knowledge graph (terms occurring in chunks) which further helps to filter out clusters of false positives.

The terms can then be linked to Wikipedia and Wikidata pages so that human users can browse the meaning of unfamiliar concepts.

This allows a scoping review to be created within minutes so a researcher can decide whether and how it should be followed up.

AMI works particularly well in bioscience which has a culture of publishing Open Access. In areas where Publisher access is Closed, AMI's ability  to retrieve and analyse theses and non-scholarly outlets (e.g. NGO) can be an advantage.

The paper will describe the AMI system and the main components and give 2-3 examples of scoping reviews that reviewers can run for themselves. All software is held in Github repos (e.g. https://github.com/semanticClimate/semantic_corpus/) under Apache2 licences. The details of each software module will be published elsewhere.

AMI is written in Python (deliberately AI-free), and has been customised in Jupyter notebooks and used in workshops. It is accessible to a wide range of citizens, for example highschoolers.  
 
I hope you can agree that a metrics-creating toolkit with examples is within the scope of your journal.

Best

====

> Dear Dr. Peter Murray-Rust,

> Thank you very much for your email.

> No worries. Please feel free to make the submission via https://www.mdpi.com/journal/metrics after you complete the research. Also, please feel free to ignore the APC/invoice requirements when you submit in the online system, we will grant the waiver to you during the processing of the manuscript. Many thanks.

> Please feel free to let me know if you have any questions. Look forward to hearing from you.

>Best regards,
Dr. Cheston Sun
Managing Editor

====
