# Inter-module transport — inputs, outputs, commonality

**Date:** 2026-12-04  
**Prompt:** [discussions/prompt_2026-12-04_module_transport.md](../discussions/prompt_2026-12-04_module_transport.md)  
**Related:** [`indexed_text`](../semantic_corpus/corpus/docs/indexed_text.md) · [siblings](modules/corpus/siblings.md) · [types_io_storage](../semantic_corpus/corpus/docs/types_io_storage.md) · [phrases_kg handoff](modules/phrases_kg/indexed_text_handoff.md)

**Constraints from design discussion**

1. Need a **transport format** among five modules: `repositories`, `corpus`, `phrases_kg`, `chatbot`, `encyclopedia`.  
2. **Do not assume a central corpus.** Downstream modules may ingest text, lists, graphs, etc. **on their own**. BagIt / `corpus` is one **optional** store and producer, not the hub.  
3. **MediaWiki** has already served as transport for semantic IPCC work; Wikimedia-community familiarity is a real advantage to keep in view.

---

## 1. Module I/O (logical products)

Types are **logical** (what crosses the boundary). Physical carriage may be JSON files, a wiki, a zip, or a local folder — see §3–4.

### 1.1 `repositories`

| | |
|--|--|
| **In** | Pilot/query config (`query_string` or AST, dates, `limit`, profile id) |
| **Out** | `hit_list` → per hit: `metadata_record` + optional `raw_bytes` (PDF/XML/HTML) + stable `paper_id` / landing URL |
| **Does not own** | Sectioning, BagIt policy, phrases, chat, encyclopedia pages |

Downstream may take hits **without** going through `corpus` (e.g. write files locally, push wiki pages, feed `legacy` sectioner).

### 1.2 `corpus`

| | |
|--|--|
| **In** | `hit_list` / `raw_bytes` / local docs; review decisions |
| **Out** | Optional **BagIt** (or Store) membership; **`indexed_text`** overlays (sectioned HTML + `text_block`s + metadata); review table |
| **Also** | Document platform / `legacy`: any messy format → **`indexed_text`** (usable with **no** bag) |
| **Does not own** | Remote search APIs, KG clustering, chat UX, wiki editorial workflow |

`corpus` is a **producer/consumer of typed artefacts**, not a mandatory bus.

### 1.3 `phrases_kg`

| | |
|--|--|
| **In** | **`indexed_text`** stream **or** flat text/captions the module indexes itself; optional **`term_set`** / glossary (skip Goal 1) |
| **Out** | **`term_set`**; **`knowledge_graph`** (bipartite term↔component, optional term↔term / clusters) |
| **Does not own** | Repository harvest, BagIt, chatbot answers, full encyclopedia content system |

### 1.4 `chatbot`

| | |
|--|--|
| **In** | **`indexed_text`** (preferred) **or** legacy export (XML paths + metadata); optional KG slices later |
| **Out** | Session answers / citations (product UI); retrieval index artefacts (implementation-local) |
| **Does not own** | Harvest, phrase extraction, encyclopedia page generation |

Independent of `phrases_kg`: same possible input type, no required edge between them.

### 1.5 `encyclopedia`

| | |
|--|--|
| **In** | **`term_set`** (from `phrases_kg` **or** manual / imported list); optional context from `indexed_text` / KG |
| **Out** | Term → page/entry bundles (definitions, links, Wikidata/Wikipedia ids, local wiki markup) |
| **Does not own** | Search harvest, bipartite clustering, chat runtime |

Already talks to **MediaWiki / Wikipedia APIs** for resolve; a **local or project MediaWiki** can also be the **store/transport** for entries.

---

## 2. Side-by-side

| Module | Primary inputs | Primary outputs |
|--------|----------------|-----------------|
| `repositories` | query / pilot | hits + bytes + metadata |
| `corpus` | hits / bytes / files | BagIt *(optional)* + **`indexed_text`** |
| `phrases_kg` | **`indexed_text`** ± terms | **`term_set`**, **`knowledge_graph`** |
| `chatbot` | **`indexed_text`** (± KG) | answers / index (local) |
| `encyclopedia` | **`term_set`** (± context) | encyclopedia **entries** / wiki pages |

```mermaid
flowchart LR
  R["repositories"]
  C["corpus"]
  IDX[("indexed_text")]
  P["phrases_kg"]
  H["chatbot"]
  E["encyclopedia"]
  TS[("term_set")]
  KG[("knowledge_graph")]
  Hits[("hits / bytes / metadata")]

  R --> Hits
  Hits -->|"optional"| C
  Hits -->|"alt: section elsewhere"| IDX
  C -->|"alt"| IDX
  IDX --> P
  IDX --> H
  P --> TS
  P --> KG
  TS --> E
```

**alt:** `indexed_text` need not come from a bag — `legacy`, a wiki export, or a module-local indexer may produce it.

---

## 3. Commonality (candidates for one transport)

| Shared product | Used by | Role in transport |
|----------------|---------|-------------------|
| **`metadata_record`** | repos → all | Bibliographic / citation identity |
| **`indexed_text`** | corpus / legacy → phrases_kg, chatbot | Sectioned text + stable block ids |
| **`term_set`** | phrases_kg → encyclopedia (± manual) | Ordered/unique terms + optional scores |
| **`knowledge_graph`** | phrases_kg → (optional) chatbot / encyclopedia | Edges citing `paper_id` / `text_block.id` / terms |
| **`encyclopedia_entry`** | encyclopedia → wiki / export | Term-keyed page body + links |

**Least common denominator for “text work”:** something that can carry **identity + prose + optional structure**.  
**Least common denominator for “concept work”:** **`term_set`**.  
**Hub type for scholarly passages:** **`indexed_text`** (already specified + JSON Schema).

What is **not** common: BagIt layout, EPMC query strings, NetworkX pickle, chatbot vector DB — those stay module-private.

---

## 4. Transport options (physical)

| Carriage | Strengths | Fit |
|----------|-----------|-----|
| **Typed JSON / JSONL + files** (`*.indexed.json`, `terms.json`, GraphML/edges) | Exact schemas; offline; CI-friendly | Default for pilots and GS offline packs |
| **BagIt / Store** | Provenance, review, JOSS corpus story | Optional when a curated collection is the product |
| **MediaWiki (project or Wikimedia)** | Human-editable; talk/history; community you already know; good for IPCC-style semantic pages; encyclopedia-native | Strong for **terms, entries, caption lists, run notes**; workable for dumping `indexed_text` as pages/sections with templates |
| **Wikidata / Wikipedia APIs** | Resolve & link | Encyclopedia enrichment — not the only bus |

### MediaWiki as transport (IPCC experience)

**Advantages**

- Editorial workflow (revise captions, term lists, glossary) without redeploying code.  
- Familiar to Wikimedia / climate knowledge communities.  
- Natural sink for **`encyclopedia`** and for **term lists** / figure-caption tables used by `phrases_kg`.  
- Can hold **run manifests** (which query, which papers) as wiki pages.

**Constraints**

- Not a substitute for **`indexed_text` JSON Schema** in automation — prefer wiki ↔ JSON **adapters** (templates / Cargo / structured data → `indexed_text` / `term_set`).  
- Large binary PDFs still live as files or commons-like storage; wiki holds **metadata + text + links**.  
- Offline / field GS packs still need **export** (XML dump, JSON) from the wiki.

**Recommended stance:** MediaWiki is a **first-class carriage** for human-facing and encyclopedia-shaped artefacts; JSON/`indexed_text` remains the **machine contract**. Same logical types; two serializers.

---

## 5. Suggested contract layers

1. **Logical types** (owned by `corpus` registry): `hit_record`, `metadata_record`, `indexed_text`, `term_set`, `knowledge_graph`, `encyclopedia_entry`.  
2. **Serializations:** JSON Schema (done for `indexed_text`); add schemas for `term_set` / entry next; MediaWiki templates that round-trip those fields — **`repositories` content stream:** [content_stream_template.md](modules/repositories/content_stream_template.md) (`ContentDocument` / metadata / text / figures / supplement / code).  
3. **No required topology:** any module may read a serialization from disk/wiki without calling `corpus` APIs.  
4. **Compile edges:** repos → hits; anything → `indexed_text` (sectioner); phrases_kg → terms/KG; encyclopedia → pages; chatbot → reads `indexed_text` only.

---

## 6. One sentence

**Five modules exchange a small set of logical products (`hits`/`metadata`, `indexed_text`, `term_set`, `knowledge_graph`, encyclopedia entries); BagIt is optional; MediaWiki is a proven human/community transport alongside JSON for the same types.**
