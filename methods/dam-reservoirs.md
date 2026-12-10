# Dam reservoir water surface from Sentinel-2 (Bisha, Hali, Rabigh, Baysh, Wadi Jazan)

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Median monthly water surface, 2017–2020 vs 2026: King Fahd Dam, Bisha 5.54 → 6.01 km²; Hali 7.51 → 5.99; Rabigh 2.30 → 3.17; Baysh 3.41 → 1.68; Wadi Jazan (from 2019) 3.49 → 1.99. Baysh's yearly median fell each year from 3.69 km² (2023) to 1.68 (2026). Rabigh stepped up after rain in Nov–Dec 2018 (1.3 → 3.7 km²) and Nov 2022–Jan 2023 (2.0 → 5.3 km²).

**Data.** Copernicus Sentinel-2 Level-2A via Earth Search (Element 84), read at 60 m. Search boxes, tiles and reservoir outlines in `data/dam-reservoirs-sites.csv`. Reservoirs match published dam coordinates (Wikipedia).

**Steps.**
1. Scenes 2017-01 to 2026-11, cloud under 10% on the tile, up to three per month (clearest).
2. Water: MNDWI > 0 or SWIR-1 < 0.06.
3. Reservoir: largest patch with water in at least 5% of dates, not touching the box edge; dilated 120 m.
4. A date is used if valid data cover at least 90% of the outline and SCL cloud/shadow/cirrus (3, 8, 9, 10) cover under 5%. Month value = largest water area among usable dates. Year value = median of months.

**Limits.** Area, not volume; 60 m pixels under-count narrow arms; Wadi Jazan only from 2019; muddy water or shadows can bias single months; Najran Valley Dam box held no reservoir and was dropped.

**Files.** `data/dam-reservoirs-monthly-2017-2026.csv` (dam, month, scene_date, water_km2). `data/dam-reservoirs-sites.csv`. Code: `code/dams.py`, run by `.github/workflows/analysis.yml` (job `dams-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 09: Water in Saudi dam reservoirs from space: Bisha, Hali, Rabigh, Baysh and Jazan, 2017–2026.* Tayf. https://tayf.space/case-studies/dam-reservoirs/. CC BY 4.0.
