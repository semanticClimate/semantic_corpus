# Module `repositories` — literature repositories

**Status:** extension  
**Owner:** Larisa Beni  
**Spec:** [`MODULE_SPEC.md`](../MODULE_SPEC.md) · **Docs:** [`docs/modules/repositories/overview.md`](../../docs/modules/repositories/overview.md)

## Role

Declarative **download → parse → semantify** of remote open repositories, emitting a **repository-independent content stream** for `corpus`, `phrases_kg`, and other apps.

Intended to **replace pygetpapers** (JOSS succession), with Europe PMC available as a first-class backend option (e.g. via pyeuropepmc). Illustrative JOSS demos: EPMC + Global South / IR pilots under scoped `limit`.

## Docs

Module-specific notes: [`docs/`](docs/) (Latin America, South Asia, …).  
JOSS / strategy: [`docs/modules/repositories/`](../../docs/modules/repositories/).

## Facilities

See `module.yaml` (`europe_pmc`, `openalex`, `scielo`, `redalyc`, `conicet`, `la_irs`, `ids`).

## Public imports

```python
from semantic_corpus.repositories import MODULE_NAME, load_meta
from semantic_corpus.repositories.europe_pmc import EuropePMC  # example adapter
```

This package is both the normalised module face and the implementation home for repository adapters / templates.
