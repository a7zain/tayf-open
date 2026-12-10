# The Line earthworks from Sentinel-2 (NEOM, 2019–2026)

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Inside a 2 km band either side of The Line (lat = 31.0825 − 0.0845 × lon, 34.45–36.55°E), ground changed since summer 2020 covers 4.1 km² (2021), 10.2 (2022), 26.1 (2023), 29.6 (2024), 32.5 (2025) and 28.6 km² (2026), along about 150 km from the Gulf of Aqaba coast (34.65°E) to 36.16°E. New change since the previous summer: 1.8 km² (2019→2020, noise level), 4.1, 7.7, 12.9, 10.6, 2.8 and 3.8 km² (2025→2026). Inland of 35.05°E: 0.6, 0.8, 5.1, 10.2, 6.2, 0.7 and 1.5 km². Inland works fell to the noise level between summer 2024 and summer 2025.

**Data.** Copernicus Sentinel-2 Level-2A via Earth Search (Element 84), read at 20 m. Seven segments 0.3° wide and 0.09° tall centred on the line (tiles 36RXS, 36RYS, 37RBM); see `data/the-line-segments.csv`. A first pass over 34.80–36.30°E, 27.80–28.40°N located the line.

**Steps.**
1. Per summer (May–August) 2019–2026: median of up to six of the clearest dates (cloud under 5%) whose image covers at least 75% of the segment box.
2. Changed: red (B04) or SWIR-1 (B11) differs by more than 20% (since 2020: against summer 2020; new: against the previous summer).
3. Kept inside the 2 km band; water removed (blue ≥ red in any summer composite, dilated 60 m); patches under 2 ha removed.

**Limits.** Change is not structure; reverted ground drops out; works beyond 2 km are not counted; narrow trenches can be missed; one noise pair; summer medians cannot date a stop to the month.

**Files.** `data/the-line-earthworks-2019-2026.csv` (summer, segment, tile, changed_since_2020_km2, changed_since_previous_summer_km2, scene_dates). `data/the-line-segments.csv`. Code: `code/line.py` (job `line-years`) and `code/line_summary.py`.

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 08: The Line from space: NEOM's earthworks, 2019–2026.* Tayf. https://tayf.space/case-studies/the-line-earthworks/. CC BY 4.0.
