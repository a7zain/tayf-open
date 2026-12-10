# Palm oasis green cover from Sentinel-2 NDVI (Al-Ahsa, Qatif, AlUla)

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Green cover (two-year mean, maximum NDVI > 0.4) 2017–18 vs 2025–26: Al-Ahsa 87.9 → 90.1 km² (+3%; lost 3.16, new 3.88, kept 81.3); Qatif 34.2 → 36.9 km² (+8%; lost 3.26, new 3.49, kept 28.6); AlUla 19.8 → 26.6 km² (+34%; lost 0.75, new 5.28, kept 18.1). 2023 spikes at Al-Ahsa (114.4 km²) and Qatif (50.1 km²) fall back in 2024.

**Data.** Copernicus Sentinel-2 Level-2A, 10 m, via Earth Search (Element 84). Boxes and tiles: Al-Ahsa 49.45–49.80°E, 25.25–25.55°N (39RUJ); Qatif 49.90–50.10°E, 26.45–26.70°N (39RUK); AlUla 37.80–38.02°E, 26.50–26.80°N (37RCK). A Madinah box (39.50–39.75°E, 24.35–24.60°N) was scanned and dropped (wadi greening after rain dominates).

**Steps.** As Case Study 07 (`methods/desert-farms.md`): 12 clearest dates per year (cloud < 5%, at most 2 per month, ≥ 75% box cover); green = max NDVI > 0.4; patches < 1 ha removed; lost = green in 2017 and 2018, in neither 2025 nor 2026; new = the reverse.

**Limits.** Green includes farms, parks, gardens and rain-driven greening; sparse groves can fall under the threshold; boxes, not districts.

**Files.** `data/palm-oases-2017-2026.csv` (year, oasis, tile, green_km2, scene_dates). `data/palm-oases-sites.csv`. Code: `code/farms.py oasis <i>`, run by `.github/workflows/analysis.yml` (job `oasis-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 10: Saudi palm oases from space: Al-Ahsa, Qatif and AlUla, 2017–2026.* Tayf. https://tayf.space/case-studies/palm-oases/. CC BY 4.0.
