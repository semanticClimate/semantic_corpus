# South Asia — open literature and thesis sources

**Module:** `repositories`  
**Status:** exploratory note (2026-11-19; moved into module `docs/` 2026-11-20; access etiquette 2026-12-04)  
**Prompts:** [south_asia / Shodhganga note](../../../../discussions/prompt_2026-11-19_repositories_south_asia_shodhganga.md) · [polite access](../../../../discussions/prompt_2026-12-04_shodhganga_polite_access.md)  
**Related:** [latin_america.md](latin_america.md) · JOSS targets — [`docs/modules/repositories/target_examples.md`](../../../../docs/modules/repositories/target_examples.md) · [query_schemas.md](../../../../docs/modules/repositories/query_schemas.md)

There is **no single SciELO-style regional portal** for South Asia. Coverage is mostly **national thesis repositories**, **Journals Online** sites, and **university IRs**. Adapters should feed the shared **`corpus` contracts** (stable IDs, BagIt, review table)—not invent a parallel layout.

---

Shodhganga is one of the module’s **three target examples** (with Europe PMC and CONICET).

## Candidate focus: Shodhganga

| | |
|--|--|
| **Name** | [Shodhganga](https://shodhganga.inflibnet.ac.in/) (INFLIBNET) |
| **What** | India’s national open reservoir of **PhD theses** (ETDs); very large (600k+ theses reported) |
| **Why for us** | Strong open full-text / metadata target for **personal/project corpora** of South Asian scholarship; aligns with “theses” as a first-class ingest material in `corpus` |
| **Working stance** | **We might work on Shodhganga** as a `repositories` adapter (or harvest recipe) when a volunteer/owner slice is available—same pattern as other GS sources: declarative config, human limits, skip-satisfied ingest into `corpus` |
| **Caveats** | No polite bulk-harvest HOWTO; `robots.txt` discourages crawling; MoU is for depositing universities — see § Access / etiquette below |

Any Shodhganga work should use **`corpus` ingest hooks**, not a one-off folder dump.

---

## Shodhganga — access / etiquette (2026-12-04)

**Question:** Does Shodhganga publish instructions for polite searching and downloading?

**Answer:** **No** third-party harvest guide. What exists is deposit policy + machine blocks, not an EPMC-style search API handbook.

| Source | Role |
|--------|------|
| [MoU](https://shodhganga.inflibnet.ac.in/newmoredetails/mou.html) / [UGC guidelines](https://shodhganga.inflibnet.ac.in/newmoredetails/UGC_Guidelines_for_Shodhganga.pdf) | Universities **joining and depositing** theses |
| [`robots.txt`](https://shodhganga.inflibnet.ac.in/robots.txt) | `User-agent: *` → **`Disallow: /`**; **`Crawl-delay: 600`**; many named bots blocked |
| INFLIBNET ETD tech notes | **Fail2Ban** + robots.txt to stop overload — defensive ops, not a harvest recipe |
| Public API | **No** official OAI/REST/OpenSearch for general harvesters |
| Intended UX | Interactive browse; per-thesis full-text (often ZIP of chapters) |

### Implications for adapters / pilots

1. Do **not** assume bulk automated search/download is permitted because theses are “open.”  
2. Prefer **tiny** declarative pilots (`limit` small), honest User-Agent, long delays, **fail fast on 403**.  
3. Contact **INFLIBNET** before anything beyond manual / micro pilots.  
4. Profile should declare `boolean` / `date_mode` honestly after probe (`query_schemas.md`: Shodhganga = TBD).  
5. Third-party CLIs that scrape Shodhganga are **not** an official policy substitute.

---

## Other main South Asian sources (map)

### Theses / ETDs

| Country | Source | Notes |
|---------|--------|--------|
| **India** | **Shodhganga** | Primary national ETD target (see above) |
| **India** | etd@IISc, CSIR e-Theses, specialist university IRs | STEM / institutional supplements |
| **Pakistan** | Pakistan Research Repository (HEC) | National PhD thesis archive |
| **Bangladesh** | Open Research Bangladesh + university IRs; DAATJ (agri) | Aggregator + IRs |
| **Nepal / Sri Lanka / Maldives / Bhutan** | University / national-library catalogues | No Shodhganga-scale national ETD portal |

Indexes (not native stores): OATD, NDLTD Global ETD Search, BASE.

### Journals / articles

| Source | Role |
|--------|------|
| BanglaJOL, NepJOL, Sri Lanka Journals Online | National OA journal portals (INASP JOL family) |
| DOAJ | Index; India + Pakistan dominate regional OA journal counts |
| IndiaRxiv | India-focused preprints |
| NDLI / OAR@INFLIBNET | Broader Indian digital library / OA initiatives |
| PakMediNet | Pakistan medical literature visibility |
| Large university IRs | Mixed articles + theses |

---

## Implications for the `repositories` module

1. Prefer **Shodhganga** (and HEC PRR) as thesis-shaped pilots for South Asia.  
2. Expect **IR-by-IR** and **JOL** work for articles—not one Europe PMC–like API.  
3. Partnership rule from series strategy still applies: prefer a **repository + volunteer** when reaching out.  
4. Keep Global South emphasis in JOSS text honest: Latin America adapters exist today; South Asia (starting with Shodhganga) is a **planned expansion**, not yet claimed as shipped.

---

## Next steps (when we pick this up)

- [x] Confirm access surface: **no** polite bulk HOWTO; `robots.txt` Disallow:/ ; no public harvest API (2026-12-04)  
- [ ] If proceeding: agree path with INFLIBNET / use only **limited** manual or approved pilots  

- [ ] Draft declarative YAML + ID stem conventions for ETDs  
- [ ] Wire through `corpus` ingest hooks; review-table QA  
- [ ] Real fixture (small open thesis set); `SC_LIVE_API=1` for live tests only  
- [ ] Owner/volunteer for ongoing adapter maintenance  
