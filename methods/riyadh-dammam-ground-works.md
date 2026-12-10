# New ground works in five Saudi cities from Sentinel-2 (2018–2026)

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Ground changed since summer 2018 by summer 2026: Riyadh (46.4–47.0°E, 24.4–25.2°N, 5,314 km² land counted) 317.8 km² (north of 24.8°N 177.5, south 140.2); Dammam, Khobar and Dhahran (49.95–50.25°E, 26.15–26.55°N, 949 km²) 99.1 km². New change since the previous summer, Riyadh: 29.6, 38.7, 31.9, 46.7, 53.1, 48.9, 97.3, 65.8 km² (2019 to 2026); Dammam: 14.7, 12.3, 18.6, 11.6, 12.1, 16.9, 21.6, 27.0 km².

**Western cities (job `west-years`).** Changed since 2018 by 2026: Jeddah (two boxes, 39.08–39.38°E, 21.30–21.90°N, 1,767 km²) 148.0 km², new change peaking at 49.9 km² in 2022→2023; Madinah (39.45–39.75°E, 24.35–24.60°N, 806 km²) 61.0 km²; Makkah (39.70–40.00°E, 21.30–21.55°N, 836 km²) 23.7 km².

**Green cover, Riyadh.** Summer NDVI > 0.3 (patches ≥ 2 ha): 36.2, 34.7, 39.1, 36.9, 32.3, 32.1, 34.6, 32.2, 41.8 km² (2018–2026). Green in both 2025 and 2026 but neither 2018 nor 2019: 16.7 km²; the reverse: 12.4 km².

**Data.** Copernicus Sentinel-2 Level-2A via Earth Search (Element 84), read at 20 m. Tiles 38RPN (Riyadh), 39RVK (Dammam). Boxes in `data/urban-ground-works-boxes.csv`.

**Steps.**
1. Per summer (May–August) 2018–2026: median of up to six clearest dates (cloud < 5%) covering ≥ 75% of the box.
2. Changed: red (B04) or SWIR-1 (B11) differs by > 20% (against summer 2018, or the previous summer).
3. Excluded: NDVI > 0.3 in any summer; blue ≥ red in any summer; patches < 2 ha.

**Limits.** Change is not buildings; reverted ground drops out; no pre-base noise year (≈0.2%/yr in open desert, Case Study 08); boxes do not cover whole metro areas; summer medians.

**Files.** `data/urban-ground-works-2018-2026.csv` (summer, box, tile, changed_since_2018_km2, changed_since_previous_summer_km2, green_km2 (Riyadh only), scene_dates). `data/urban-ground-works-boxes.csv`. Code: `code/urban.py` (jobs `urban-years`, `west-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 11: How fast Saudi cities are building: Riyadh, Jeddah, Dammam, Madinah and Makkah from space, 2018–2026.* Tayf. https://tayf.space/case-studies/riyadh-dammam-ground-works/. CC BY 4.0.
