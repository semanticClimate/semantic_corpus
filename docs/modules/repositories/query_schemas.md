# Query schemas by repository

**Module:** [`repositories`](overview.md)  
**Related:** [declarative_controls.md](declarative_controls.md) · [target_examples.md](target_examples.md)  
**Date:** 2026-11-27

What each in-tree adapter actually does with `query` / pilot `query_string` today, and where **simple** queries can share one front-end shape.

**Pilot layer (shared):** `query_string` + optional `start_date` / `end_date` + `limit` — see declarative controls. Profiles decide how that maps to the wire.

---

## Capability classes

| Class | Wire pattern | Boolean on remote |
|-------|--------------|-------------------|
| **A — native boolean API** | One query string (or fielded DSL) sent intact | Yes (vendor dialect) |
| **B — free-text search param** | `q` / `query` / `search` = bag of words or phrase | Partial or none; often AND-ish |
| **C — free-text + strip wrappers** | Same as B after `strip("()\"' ")` | **Degraded** — EPMC-style `(…) OR …` broken |
| **D — path / local match** | Query in URL path and/or client-side term filter | Not real boolean |
| **E — DSpace discover** | `/discover` + `query` + **filter triples** (`filtertype` / `filter_relational_operator` / `filter`) | Text search degraded; **facets** for type/date/author — see [dspace_syntax.md](dspace_syntax.md) |

---

## Per-repository summary

| Repo | Class | Param / wire | Dates | Boolean today | Notes |
|------|-------|--------------|-------|---------------|--------|
| **Europe PMC** | A | `query=` full string; dates folded in as `FIRST_PDATE:[from TO to]` | **Yes** | **Native** `AND`/`OR`/`NOT`, fields e.g. `HAS_FT:Y` | Reference target; strongest |
| **arXiv** | A | `search_query=`; optional `(query) AND (cat:x OR cat:y)` | Via arXiv DSL / not pilot dates in adapter | **Native** (arXiv Lucene-like: `ti:`, `au:`, `AND`/`OR`) | Categories via kwargs |
| **OpenAlex** | B (+ filters) | `search=` free text; dates as `filter=from_publication_date:…,to_publication_date:…` | **Yes** (separate filters) | Soft / relevance search — **not** EPMC boolean | Good for simple keywords |
| **SciELO** | B | `q=` + `count`/`from`/`output`/`format` | **Ignored** | Untyped free text (portal) | No stable date API in adapter |
| **CONICET** | C + **E** | `query=` + `rpp` on `/discover`; target: DSpace **filter triples** (e.g. `type`=`Tesis`) | **Ignored** today | **Degraded** text; facets via filters | Reference DSpace IR — [dspace_syntax.md](dspace_syntax.md) |
| **Kerwa** | C (+ E if DSpace) | `query=` + `rpp` (+ kwargs) | via kwargs if any | **Degraded** | Same strip; reuse E filters when site is DSpace |
| **UChile** | C (+ E if DSpace) | `query=` + `rpp` | — | **Degraded** | Same strip; E when applicable |

| **UNAL** | C | REST `query=` + `size`; HTML fallback `query` + `spc.rpp` | kwargs | **Degraded** | Strip then REST/HTML |
| **UNAM** | C | `q=` | kwargs | **Degraded** | Strip |
| **USP** | C | `search[]=` + optional `filter[]` (faculty / thesis vs papers) | — | **Degraded** strip; filters are **structured**, not boolean text | Good candidate for structured simple query |
| **UBA** | C | `s1.query=` (+ faculty source routing) | — | **Degraded** | Multi-faculty fan-out |
| **Redalyc** | C / D | Path `…/{encoded_query}/…` or legacy `q=`; fallback **any-term** match on title/abstract | **Ignored** | **Degraded** / client OR-of-tokens | Least like boolean IR |
| **Shodhganga** | TBD | Planned HTML IR / API | TBD | Declare after probe | Target example; not in-tree yet; **no** polite bulk-download guide — see [south_asia.md](../../../semantic_corpus/repositories/docs/south_asia.md) § access |

---

## What “simple query” means (unification zone)

A **simple** pilot query is one that all class B/C (and A) remotes can accept without a vendor DSL:

1. **One language bag-of-words or one phrase** — e.g. `cambio climatico`, `climate change adaptation`, `"marine heatwave"`  
2. **No** nested `AND`/`OR`/`NOT`, field tags, or date literals inside the string  
3. **Dates and limit** stay on the shared pilot fields (`start_date`, `end_date`, `limit`), not inside `query_string`  
4. Optional later: **all-terms vs any-term** as an explicit pilot flag (default all-terms), compiled per profile

### Unify here

| Shared pilot shape | Maps to |
|--------------------|---------|
| `query_string: "climate adaptation"` (unquoted tokens) | EPMC / arXiv / OpenAlex / SciELO as-is; IR scrapers after strip (no-op if no wrappers) |
| `query_string: '"marine heatwave"'` (single phrase) | EPMC/arXiv keep quotes; class C **strips** quotes today → document as phrase loss **or** stop stripping when no `AND`/`OR`/`(`/`)` |
| `start_date` / `end_date` | EPMC embed; OpenAlex `filter`; others **warn + local_filter** or omit |
| `limit` | All adapters |

So: **simple keyword / single-phrase + external dates + limit** is the unification layer for multi-repo pilots.

### Do not unify on the wire (compile instead)

| User intent | Keep as AST / compile per profile |
|-------------|-----------------------------------|
| `A OR B` | EPMC/arXiv native; OpenAlex ≈ weaker; IRs → two searches + merge **or** refuse |
| `A AND B` | Native where supported; IRs ≈ space-separated (implicit AND) if lucky |
| Fielded (`HAS_FT:Y`, `ti:`, OpenAlex filters) | Profile-specific extras, not shared `query_string` |
| Document type / author / date **facets** on DSpace | Class **E** filter triples — [dspace_syntax.md](dspace_syntax.md) |
| Redalyc path encoding / USP `filter[]` | Profile structured params |

---

## Recommended front-end (small AST)

For pilots that stay simple **or** grow carefully:

```text
SimpleQuery = {
  terms: [string] | phrase: string,   # prefer one mode
  match: all | any,                   # default all
  start_date?, end_date?,
  limit
}
```

- **Compile to EPMC/arXiv:** join with `AND` / quote phrase; attach date clause or filters.  
- **Compile to OpenAlex:** `search=` + date `filter`.  
- **Compile to class C IRs:** join with spaces (all) or run N queries and union (any); **do not** emit `(A OR B)` strings that get stripped into nonsense.  
- **Full boolean** only when `profile.boolean == native` (EPMC, arXiv today).

CQL remains the long-term *formal* boolean language if you need one standard; Lucene/EPMC dialects stay compile targets.

---

## One sentence

**Shared schema for everyone: simple free-text (or one phrase) + dates + limit; only Europe PMC and arXiv get real boolean on the wire today — other repos need degraded or multi-request compilation, not a pasted EPMC string.**
