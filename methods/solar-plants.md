# Solar plant build-out from Sentinel-2 (Sakaka, Sudair, Al Shuaibah)

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Panel arrays cover 4.90 km² at Sakaka PV (300 MW; all present in 2020), 16.35 km² at Sudair PV (1,500 MW; 4.02 km² in 2023, 16.34 km² in 2024) and at least 43.23 km² at Al Shuaibah PV (2,660 MW, Shuaibah 1 and 2 together; 39.39 km² in 2024, 43.23 km² in 2025; the southern end lies outside the tile used). Sakaka and Al Shuaibah give 61–62 MW per km² of array; Sudair 92, because more bright sand between rows is excluded.

**Data.** Copernicus Sentinel-2 Level-2A, 10 m, via Earth Search (Element 84). Boxes and tiles: Sakaka 40.03–40.17°E, 29.67–29.79°N (37RFN); Sudair 45.52–45.78°E, 25.63–25.86°N (38RNP); Al Shuaibah 39.45–39.72°E, 20.66–20.90°N (37QED). The tile is the one covering most of the box in its worst year.

**Steps.**
1. For each year 2018–2026, the median of up to six of the clearest dates (cloud under 5%) whose image covers at least 75% of the box.
2. New dark surface: red (B04) below 65% of its 2018 value, and SWIR-1 (B11) below 90% of its 2018 value (not brighter). On Saudi sand, SWIR-1 alone drops only 10–25% over PV.
3. Array: patches of at least 5 ha that are new dark surface in both 2025 and 2026. At Al Shuaibah only the largest cluster is kept (removes a coastal lagoon).
4. Year by year: area of the array that is new dark surface in that year.

**Limits.** Array area is not fenced area. One median image per year. Al Shuaibah is partly outside the tile. Capacities and dates come from public sources (pv magazine 2019, Enerdata 2023, MEES 2025, Global Energy Monitor).

**Files.** `data/solar-plants-2018-2026.csv` (year, plant, tile, array_km2, scene_dates). `data/solar-plants-sites.csv` (plant, nameplate_mw, box, tile, array_km2_2026, mw_per_km2). Code: `code/solar.py`, run by `.github/workflows/analysis.yml` (job `solar-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 06: Saudi solar plants from space: Sakaka, Sudair and Al Shuaibah, 2018–2026.* Tayf. https://tayf.space/case-studies/solar-plants/. CC BY 4.0.
