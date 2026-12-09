# Tarut Bay shore vegetation (mangroves) from Sentinel-2

Ahmed Zainaddin · Tayf Open Data · release 0.2 · 8 December 2026

**Finding.** Between Oct–Dec 2019 and Oct–Dec 2026, green shore vegetation in Tarut Bay (Eastern Province, Saudi Arabia), which is mostly grey mangrove (*Avicennia marina*), grew from 2.86 to 5.42 km². Dense canopy grew from 1.22 to 3.24 km². Comparing 2019–20 with 2025–26, dense canopy was new on 1.74 km², stable on 1.91 km² and lost on 0.16 km². The largest gains are on Tarut Island's north shore, Ras Tanura's south shore and the Safwa coast.

**Data.** Copernicus Sentinel-2 Level-2A, 10 m, via Earth Search (Element 84). Tiles 39RUK and 39RVK are merged per date. Study box: 49.99–50.12°E, 26.47–26.70°N. Reflectance = DN × 0.0001. Earth Search has already removed the 2022+ offset (`earthsearch:boa_offset_applied`).

**Steps.**
1. For each year 2019–2026, take the five clearest dates in October–December with under 10% cloud on both tiles, and use their median.
2. Sea: NDWI = (green − NIR)/(green + NIR) above 0 in at least half the scenes, in water bodies of at least 2 km², using the median across all years. This gives one fixed shoreline.
3. Persistent green: median NDVI above 0.3, and NDVI above 0.3 in at least 3 of the 5 scenes. This drops algae and seagrass that are only exposed at low tide.
4. Shore only: patches within 1 km of the sea that reach within 300 m of it, at least 0.1 ha. The Dammam corniche (irrigated landscaping) is excluded.
5. Fixed zone: the union of step 4 over all years (6.84 km²). Each year is counted inside that zone as green (NDVI above 0.3) and dense canopy (median NDVI above 0.45).

**Limits.** At 10 m, mangrove cannot be told apart from salt-marsh shrubs. Tide on the scene dates can still lower a single year's figure. There is no field validation yet. Year-to-year changes of a few percent are noise. The growth fits the known planting programmes by Aramco and NCVC, but these images do not prove that the planting caused it.

**Files.** `data/tarut-bay-shore-vegetation-2019-2026.csv` (year, area, vegetated_km2, dense_km2). Code: `code/mg_scan.py`, `code/mg_mask.py`, `code/mg_analyze.py`, `code/mg_figs.py`.

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 03: Tarut Bay mangroves, 2019–2026.* Tayf. CC BY 4.0.
