# Prompt archive — Shodhganga polite search / download

**Date:** 2026-12-04  
**Derived docs:** [semantic_corpus/repositories/docs/south_asia.md](../semantic_corpus/repositories/docs/south_asia.md) (§ Shodhganga access / etiquette)

## Prompt (verbatim)

does Shodghanga have instructions for polite searching and downloading

## Discussion (outcomes)

- **No** published third-party “polite harvest / bulk download” HOWTO from Shodhganga/INFLIBNET.
- **MoU / UGC guidelines** cover universities **joining and depositing** theses, not external crawler etiquette.
- **[`robots.txt`](https://shodhganga.inflibnet.ac.in/robots.txt):** `User-agent: *` → `Disallow: /`; also `Crawl-delay: 600`; many named bots blocked. Signals discouragement of automated site-wide crawling.
- **Ops stance** (INFLIBNET ETD2023 notes): `robots.txt` + Fail2Ban to limit overload / abusive bots — defensive, not a harvest recipe.
- **No** official public OAI/REST/OpenSearch API for general harvesters; intended path is interactive browse + per-thesis download (ZIP of chapters available in the UI).
- **Implication for `repositories`:** do not treat EPMC-style bulk search as allowed by default; contact INFLIBNET for anything beyond tiny manual pilots; use low `limit`, honest UA, delays, fail-fast on 403.
