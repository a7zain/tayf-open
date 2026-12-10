# Coastline change (land reclamation and dredging) at Saudi coastal projects, from Sentinel-2

Ahmed Zainaddin · Tayf Open Data · release 0.3 · 10 December 2026

**Finding.** Between 2017–18 and 2025–26, sea turned into land on 7.85 km² of the Dammam–Al Khobar coast, 4.78 km² at Ras Al-Khair (King Salman maritime complex, almost all in 2018–19), 1.58 km² at Shura Island (Red Sea Global) and 0.75 km² on the Jeddah waterfront. At Port of NEOM, Duba, 1.31 km² of land turned into water, mainly a new basin of 1.15 km² dug in 2023–25. Shura's land-to-sea figure (4.50 km²) is an upper bound, because it includes tidal fringe on shallow sand.

**Data.** Copernicus Sentinel-2 Level-2A, 10 m, via Earth Search (Element 84). One tile per site, chosen by its coverage of the site box in its worst year: 39RUL (Ras Al-Khair, 49.10–49.32°E, 27.42–27.60°N), 39RVK (Dammam–Al Khobar, 50.05–50.25°E, 26.28–26.48°N), 37QED (Jeddah, 39.05–39.20°E, 21.45–21.68°N), 36RYR (Port of NEOM, 35.42–35.66°E, 27.45–27.68°N), 36RZP (Shura Island, 36.84–37.06°E, 25.40–25.60°N). Items without a cloud-optimised GeoTIFF asset are skipped.

**Steps.**
1. For each year 2017–2026, take up to six of the clearest dates (cloud under 10%) whose image covers at least 90% of the box, one scene per date.
2. Water in a year: NDWI = (green − NIR)/(green + NIR) above 0 in at least half of the scenes that saw the pixel.
3. Base sea: water in both 2017 and 2018, in a water body of at least 2 km². Base land: land in both years.
4. Sea turned land: base sea that is land in both 2025 and 2026. Land turned sea: base land that is water in both 2025 and 2026.
5. Keep only changes within 1 km of the base sea, in pixels seen at least twice in every year, in patches of at least 0.5 ha.
6. The yearly series compares each single year with the base, so it moves with the tide; the headline uses step 4.

**Limits.** NDWI alone separates water and land, so on shallow bright sand the tide can flip pixels. Each site is one box of about 20 km; reclamation outside it is not counted. Reclamation before 2017 is part of the base. Jubail city coast (39RUK, 49.55–49.78°E, 26.90–27.06°N): 0.75 km² sea to land, mostly a new pier platform in 2019–20 at the box's northern edge. No survey or developer maps were used to check the figures.

**Files.** `data/coastal-change-2017-2026.csv` (year, site, tile, sea_to_land_km2, land_to_sea_km2, scene_dates). `data/coastal-change-sites-2017-2026.csv` (site box, tile, period, totals). Code: `code/reclaim.py`, run by `.github/workflows/analysis.yml` (job `reclaim-years`).

**Cite.** Zainaddin, A. (2026). *Tayf Case Study 05: Land from the sea: six Saudi coastal sites, 2017–2026.* Tayf. https://tayf.space/case-studies/coastal-reclamation/. CC BY 4.0.
