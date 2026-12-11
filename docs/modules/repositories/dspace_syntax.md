# DSpace discover / filter syntax

**Module:** [`repositories`](overview.md)  
**Related:** [query_schemas.md](query_schemas.md) · [declarative_controls.md](declarative_controls.md) · CONICET target  
**Date:** 2026-12-09

**Why:** Many institutional repositories (including **CONICET Digital**) run **DSpace** (or DSpace-like) UIs. Their search URLs share a common **discover + filter** pattern. Treating that as a **capability class** lets one declarative profile shape cover many IRs—not a CONICET one-off.

---

## 1. Capability class

| Class | Name | Wire pattern |
|-------|------|--------------|
| **E — DSpace discover** | `dspace_discover` | `GET {base}/discover` with `query` (or site-specific search param) + zero or more **filter triples** |

Class E **composes with** free-text search (class B/C): text goes in `query`; facets go in structured filters—**not** inside the query string.

---

## 2. Core query parameters

| Param | Role | Example |
|-------|------|---------|
| `query` | Free-text search (bag-of-words / phrase; Boolean usually **degraded**) | `justicia climatica` |
| `rpp` | Results per page | `10` or `20` |
| `page` / `offset` | Pagination (site-dependent) | as documented per profile |

CONICET today: `https://ri.conicet.gov.ar/discover?query=…&rpp=…`

---

## 3. Filter triples (facet syntax)

DSpace XMLUI-style discover filters are repeated as **three coordinated params** (one facet constraint):

| Param | Role |
|-------|------|
| `filtertype` | Which index/facet field (e.g. `type`, `author`, `dateIssued`, `subject`) |
| `filter_relational_operator` | Match mode: typically `equals`, `contains`, `notequals`, … |
| `filter` | Value to match (must match the facet’s displayed/coded value) |

**Meaning of a common thesis filter:**

```text
filtertype=type
filter_relational_operator=equals
filter=Tesis
```

→ keep only items whose **document type** (`type`) **equals** **`Tesis`**.

### Worked example — CONICET theses on climate justice

```text
https://ri.conicet.gov.ar/discover?query=justicia+climatica&filtertype=type&filter_relational_operator=equals&filter=Tesis
```

| Piece | Intent |
|-------|--------|
| `query=justicia+climatica` | Free-text subject |
| `filtertype=type` | Facet = document type |
| `filter_relational_operator=equals` | Exact type match |
| `filter=Tesis` | Value = thesis (use exact facet label: `Tesis` / `TESIS` as the site shows) |

Stack more facets by repeating the triple (author, year, language, …)—order and repetition rules are site-specific; profiles should document them.

---

## 4. Declarative profile sketch (target)

Shared pilot stays simple; **filters are profile-structured**, not stuffed into `query_string`:

```yaml
# pilot
query_name: conicet_climate_justice_theses
repository: conicet
query_string: justicia climatica
limit: 10
formats: [pdf, metadata]

# profile / pilot extras (DSpace)
dspace:
  discover_path: /discover
  query_param: query
  rpp_param: rpp
  filters:
    - filtertype: type
      filter_relational_operator: equals
      filter: Tesis
```

Engine compiles to discover URL params; class-C strip still applies only to `query_string`, **not** to filter values.

---

## 5. Implementation notes (today → target)

| Today (in-tree CONICET) | Target |
|-------------------------|--------|
| `query` + `rpp` only ([`conicet.py`](../../../semantic_corpus/repositories/conicet.py)) | Pass through `filters[]` as DSpace triples |
| Thesis restriction only via UI or ad hoc URL | Declarative `filters` on pilot/profile |
| Kerwa / UChile / other DSpace IRs copy-paste scrapers | Shared **`dspace_discover`** capability + per-site `base_url` / facet maps |

**Do not** claim EPMC-like Boolean inside `query` for DSpace. Use **filters** for type/date/author when the facet exists; document degraded text search honestly ([query_schemas.md](query_schemas.md)).

---

## 6. One sentence

**DSpace syntax for our module means discover free-text `query` plus optional `filtertype` / `filter_relational_operator` / `filter` triples—exemplified by CONICET `type equals Tesis`—as a reusable IR capability, not a one-repo hack.**
