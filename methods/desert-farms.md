# Irrigated farmland from Sentinel-2 NDVI (Al Jouf, Tabuk, Wadi Ad-Dawasir)

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Cropped land under centre pivots (two-year mean) fell from 210.3 to 134.9 km² at Al Jouf, Tabarjal and Basita (−36%), from 76.5 to 65.4 km² at Tabuk (−15%) and from 340.2 to 288.3 km² at Wadi Ad-Dawasir (−15%) between 2017–18 and 2025–26; about 627 to 489 km² in total (−22%). Land cropped in both early years and in neither late year: 80.7, 17.0 and 74.7 km²; the reverse: 25.0, 11.6 and 33.8 km². All three sites dip in 2019–20, after the green fodder ban took effect (5 Nov 2018), recover by 2022–23 and fall again in 2024–25.

**Qassim (job `qassim-years`).** Two boxes, west 43.55–43.95°E, 26.05–26.40°N (38RLQ; southern fifth outside the tile) and east 44.05–44.45°E, 26.15–26.50°N (38RMQ): 219.8 → 256.3 km² (+17%); abandoned 46.8, new 67.8 km²; peak 346–363 km² in 2023–24.

**Data.** Copernicus Sentinel-2 Level-2A, 10 m, via Earth Search (Element 84). Boxes and tiles: Al Jouf 38.05–38.45°E, 30.30–30.62°N (37RDP); Tabuk 36.45–36.85°E, 28.45–28.75°N (37RBM); Wadi Ad-Dawasir 44.70–45.10°E, 20.25–20.60°N (38QMH). A fourth box near Hail (41.30–41.70°E, 26.65–26.95°N) held about 0.2 km² of crops and was dropped.

**Steps.**
1. For each year 2017–2026, up to 12 of the clearest dates (cloud under 5%), at most two per month, whose valid pixels cover at least 75% of the box. All site-years reached 12.
2. Cropped in a year: maximum NDVI over those dates above 0.4.
3. Patches under 1 ha removed.
4. Abandoned: cropped in 2017 and 2018, cropped in neither 2025 nor 2026. New: the reverse. Kept: cropped in at least one year of each pair.

**Limits.** Boxes, not whole farming regions. NDVI > 0.4 includes palms and other green cover. Short crops between scene dates can be missed. Cause of change (policy, water, economics) is not observed.

**Files.** `data/desert-farms-2017-2026.csv` (year, site, tile, cropped_km2, scene_dates). `data/desert-farms-sites.csv` (site, box, tile, two-year means, change_pct, abandoned_km2, new_km2, kept_km2). Code: `code/farms.py`, run by `.github/workflows/analysis.yml` (jobs `farms-years`, `qassim-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 07: Saudi desert farms from space: Al Jouf, Tabuk and Wadi Ad-Dawasir, 2017–2026.* Tayf. https://tayf.space/case-studies/desert-farms/. CC BY 4.0.
