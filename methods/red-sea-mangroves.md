# Red Sea shore vegetation (mangroves) at six Saudi sites, from Sentinel-2

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 9 December 2026

**Finding.** At six Saudi Red Sea mangrove sites (Yanbu north coast; Rabigh, Khor Al-Kharrar; Al Lith; Al Qunfudhah; Jazan; Farasan Islands), green shore vegetation averaged 10.53 km² in Oct–Dec 2019–20 and 11.25 km² in Oct–Dec 2025–26, and dense canopy 7.10 and 7.53 km². Single years ranged from 9.4 to 12.9 km², so the overall change is within tide noise. Rabigh is the clear gain: green shore 1.15 to 1.47 km² (+28%), dense canopy 0.62 to 0.88 km² (about +40%), new on 0.17 km² and lost on 0.001 km². Al Qunfudhah (dense 0.13 to 0.04 km²) and Al Lith (0.83 to 0.71 km²) lost dense canopy; both are small numbers.

**Data.** Copernicus Sentinel-2 Level-2A, 10 m, via Earth Search (Element 84). One tile per site, chosen by how much of the site box it covers: 37QCG (Yanbu, 37.85–38.25°E, 24.05–24.35°N), 37QDF (Rabigh, 38.75–39.10°E, 22.75–23.10°N), 37QFC (Al Lith, 40.05–40.45°E, 19.95–20.35°N), 37QGB (Al Qunfudhah, 40.95–41.35°E, 18.90–19.30°N), 38QKD (Jazan, 42.40–42.80°E, 16.75–17.15°N), 37QHU (Farasan, 41.70–42.20°E, 16.50–16.95°N). Reflectance = DN × 0.0001, with the 2022+ offset already removed by Earth Search.

**Steps.**
1. For each year 2019–2026, take the five clearest dates in October–December with under 10% cloud, one scene per date, and use their median.
2. Sea: NDWI above 0 in at least half the scenes, in water bodies of at least 2 km², using the median across all years.
3. Persistent green: median NDVI above 0.3, and NDVI above 0.3 in at least 60% of the scenes that saw the pixel, with at least 3 such scenes.
4. Shore only: patches within 1 km of the sea that reach within 300 m of it, at least 0.1 ha, and more than 30 m from inland ponds (salt-pan and fish-farm bank algae). At Al Lith the box 40.05–40.24°E, 20.17–20.35°N (salt pans and aquaculture) is excluded.
5. Fixed zone: the union of step 4 over all years, limited to pixels seen in every year (15.23 km² over the six sites). Each year is counted inside that zone as green (NDVI above 0.3) and dense canopy (median NDVI above 0.45).
6. Change: dense canopy in 2019–20 against 2025–26. New = dense in both 2025 and 2026 and in neither 2019 nor 2020. Lost = dense in both 2019 and 2020 and in neither 2025 nor 2026.

**Limits.** At 10 m, mangrove cannot be told apart from salt-marsh shrubs. Tide moves single years by up to about 20%, so changes under about 10% are noise. The boxes cover the main stands near each town, not the whole coast, and parts of some boxes fall outside the chosen tile. The Al Lith exclusion box was drawn by hand. There is no field validation yet. The Rabigh gain matches Petro Rabigh's planting in Kharar Bay from 2022, but these images do not prove that the planting caused it.

**Files.** `data/red-sea-shore-vegetation-2019-2026.csv` (year, site, tile, vegetated_km2, dense_km2, scene_dates). `data/red-sea-sites-2019-2026.csv` (site box, tile, zone, change totals, two-year means). Code: `code/rs_mangroves.py`, run by `.github/workflows/analysis.yml` (job `redsea-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 04: Red Sea mangroves, 2019–2026: six Saudi coastal sites.* Tayf. https://tayf.space/case-studies/red-sea-mangroves/. CC BY 4.0.
