# Prompt archive — inter-module transport format

**Date:** 2026-12-04  
**Derived docs:** [docs/transport_format.md](../docs/transport_format.md)

## Prompt (verbatim)

We need a transport format between the 5 modules (repository, corpus, phrases_kg, chatbot, encyclopedia. Please outline the inputs and outputs of each module. Then look for commonality.
Do not assume that there will be a central corpus . The downstream modules can ingest text, lists, etc. by themselves.

We have used Mediawiki as a transport for our semantic IPCC work. We can see advatanges of working with this as we know the Wikimedia community

## Discussion (outcomes)

- Outlined I/O for all five modules without requiring BagIt as hub.
- Common logical products: metadata/hits, `indexed_text`, `term_set`, `knowledge_graph`, encyclopedia entries.
- Physical carriage: JSON (machine default) **and** MediaWiki (human/community; IPCC precedent) via adapters — same types, two serializers.
- Downstream may self-ingest; `corpus` remains optional producer/store.
