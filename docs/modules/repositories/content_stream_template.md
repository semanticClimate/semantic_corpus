# Content-stream template (MediaWiki)

**Date:** 2026-12-07  
**Module:** [`repositories`](overview.md)  
**Related:** [transport_format.md](../../transport_format.md) · [`indexed_text`](../../../semantic_corpus/corpus/docs/indexed_text.md) · [strategy.md](strategy.md)

**Intent:** define the **repository-independent output stream** emitted after download / parse / semantify. Physical carriage for this contract is **MediaWiki templates** (human-editable, IPCC-proven); JSON/`indexed_text` remains the machine twin ([transport_format.md](../../transport_format.md)).

**Template sources:** [`semantic_corpus/repositories/templates/mediawiki/`](../../../semantic_corpus/repositories/templates/mediawiki/)

---

## 1. Design rules

| Rule | Meaning |
|------|---------|
| **One schema out** | Consumers read the same templates whether the source was Europe PMC, IPCC AR6, or a thesis IR |
| **Extensible** | Unknown named parameters are **preserved** (forward-compatible); source-specific extras use `extra_*` or a documented `|extras=` JSON blob |
| **Sparse OK** | Missing sections use explicit placeholders (`status=absent` / `status=placeholder`) — do not invent content |
| **IDs stable** | Every document has `paper_id`; blocks/figures/supplements/code have fragment ids under that stem |
| **Binaries by link** | Wiki holds metadata + text + captions; PDFs/images/archives live as files or URLs (`file=` / `url=`) |

---

## 2. Template set (MediaWiki)

| Template | Role |
|----------|------|
| `{{ContentStream}}` | Stream / run wrapper (optional): query, profile, limit, emitted page list |
| `{{ContentDocument}}` | One scholarly or grey document (header + identity) |
| `{{ContentMetadata}}` | Bibliographic / provenance fields |
| `{{ContentTextBlock}}` | One ordered text unit (paragraph, heading, abstract, …) |
| `{{ContentFigure}}` | Figure / plate / map with caption + media link |
| `{{ContentSupplement}}` | Supplemental data (dataset, SI PDF, table) — **placeholder allowed** |
| `{{ContentCode}}` | Associated code / notebook / script — **placeholder allowed** |

Canonical page shape for one document:

```wikitext
{{ContentDocument
|schema_version=1
|paper_id=
|id_scheme=v1
|source_profile=
|doc_kind=article
|title=
}}

== Metadata ==
{{ContentMetadata
|title=
|authors=
|year=
|doi=
|language=
|license=
|landing_url=
|container_title=
|...
}}

== Text ==
{{ContentTextBlock|id=…|kind=abstract|order=1|text=…}}
{{ContentTextBlock|id=…|kind=paragraph|order=2|text=…}}

== Figures ==
{{ContentFigure|id=…|label=Figure 1|caption=…|file=…|url=…}}

== Supplemental data ==
{{ContentSupplement|id=…|kind=dataset|status=placeholder|description=…}}

== Code ==
{{ContentCode|id=…|status=absent|description=No associated code for this item}}
```

Full parameter tables and wikitext definitions: see the files under `templates/mediawiki/`.

---

## 3. Core fields (logical → template params)

### 3.1 Document identity (`ContentDocument`)

| Param | Required | Notes |
|-------|----------|--------|
| `schema_version` | yes | Start at `1` |
| `paper_id` | yes | Stable id (e.g. `europe_pmc_PMC7719169`, `ipcc_ar6_wg1_ch3`, `thesis_shodh_…`) |
| `id_scheme` | yes | e.g. `v1` |
| `source_profile` | yes | Declarative profile id: `europepmc`, `ipcc_ar6`, `thesis`, … |
| `doc_kind` | yes | `article` \| `report_chapter` \| `thesis` \| `grey` \| `other` |
| `title` | recommended | Denormalised for page display |
| `extras` | no | Opaque JSON string for forward extension |

### 3.2 Metadata (`ContentMetadata`)

Common: `title`, `authors`, `year`, `date`, `doi`, `language`, `license`, `landing_url`, `abstract_short`, `container_title`, `publisher`, `keywords`.

**Profile extensions** (optional; ignore if empty):

| Profile | Extra params (examples) |
|---------|-------------------------|
| `europepmc` | `pmid`, `pmcid`, `is_oa`, `source_api=europepmc` |
| `ipcc_ar6` | `wg`, `chapter`, `report=AR6`, `figure_spm_id` |
| `thesis` | `degree`, `institution`, `department`, `advisor`, `thesis_id`, `ir_handle` |

### 3.3 Text (`ContentTextBlock`)

Aligns with `text_block` / `indexed_text`: `id`, `kind`, `order`, `text`, optional `parent_id`.

### 3.4 Figures (`ContentFigure`)

`id`, `label`, `caption`, `file` and/or `url`, optional `order`, `credit`, `source_figure_id`.

### 3.5 Supplemental data & code (placeholders first-class)

| Template | `status` values | Intent |
|----------|-----------------|--------|
| `ContentSupplement` | `present` \| `placeholder` \| `absent` | Datasets, SI files, extended tables |
| `ContentCode` | `present` \| `placeholder` \| `absent` | Repos, notebooks, scripts |

When unknown at harvest time, emit **`status=placeholder`** with a short `description` rather than omitting the section—so downstream apps can reserve slots.

---

## 4. Examples (same templates, different `source_profile`)

| Example | `source_profile` | `doc_kind` | Notes |
|---------|------------------|------------|-------|
| **Europe PMC article** | `europepmc` | `article` | Implemented path; PMID/PMCID in metadata; JATS/PDF → text blocks + figures |
| **IPCC AR6** | `ipcc_ar6` | `report_chapter` | Chapter/figure-caption oriented; WG/chapter fields; often caption-heavy streams |
| **Thesis** | `thesis` | `thesis` | **Not yet implemented** as a harvest profile; template reserved (degree, institution, handle) |

Filled wikitext specimens:

- [Example_EuropePMC.wiki](../../../semantic_corpus/repositories/templates/mediawiki/examples/Example_EuropePMC.wiki)  
- [Example_IPCC_AR6.wiki](../../../semantic_corpus/repositories/templates/mediawiki/examples/Example_IPCC_AR6.wiki)  
- [Example_Thesis.wiki](../../../semantic_corpus/repositories/templates/mediawiki/examples/Example_Thesis.wiki) *(illustrative only)*

---

## 5. Stream wrapper

A harvest run may emit a list page:

```wikitext
{{ContentStream
|schema_version=1
|run_id=
|source_profile=europepmc
|query=
|limit=2
|emitted=PageA, PageB
|status_summary=
}}
```

Each listed page is one `ContentDocument` instance.

---

## 6. Relation to JSON / `indexed_text`

| MediaWiki | Machine twin |
|-----------|----------------|
| `ContentDocument` + `ContentMetadata` + `ContentTextBlock`* | ≈ `indexed_text` (`paper_id`, `metadata`, `blocks`) |
| `ContentFigure` | blocks with `kind=figcaption` **and/or** separate figure records with media URLs |
| `ContentSupplement` / `ContentCode` | extension objects on the document (not required for phrases_kg v1) |

Adapters: wiki → JSON for CI/automation; JSON → wiki for editorial IPCC-style workflows.

---

## 7. One sentence

**The `repositories` content stream is a MediaWiki-templated, extensible document record (metadata + text blocks + figures, with explicit slots for supplemental data and code) that is the same for Europe PMC, IPCC AR6, and theses—only `source_profile` and sparse extra fields differ.**
