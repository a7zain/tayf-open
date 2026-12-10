# Tayf Open Data · طيف — البيانات المفتوحة

Tayf (طيف, "spectrum") is an independent Earth observation initiative based in Saudi Arabia. We measure the environmental footprint of industrial sites in Arabia from free satellite data and publish every result with its data, method and code, so anyone can check it.

Website: https://tayf.space · DOI: [10.5281/zenodo.25005857](https://doi.org/10.5281/zenodo.25005857) · Author: Ahmed Zainaddin · Last updated: 9 December 2026 · Release 0.3

## Datasets

| Dataset | What it holds | Period | File |
| --- | --- | --- | --- |
| Gas flare sites, Eastern Province | 141 hot spots at Abqaiq, Ras Tanura and Jubail Industrial City, 23 of them persistent, with coordinates and how often each was seen | Jan 2025 – Nov 2026 | [CSV](data/flare-sites-eastern-province-2025-2026.csv) · [GeoJSON](data/flare-sites-eastern-province-2025-2026.geojson) |
| Monthly flare counts | Hot spots per area per month, with the Sentinel-2 scene used | Jan 2025 – Nov 2026 | [CSV](data/flare-monthly-counts-2025-2026.csv) |
| Flare monitor | Each month since Jan 2025: scene used, hot spots, published sites lit, new hot spots; and lit or not per site. Updated monthly | Jan 2025 – latest month | [By area (CSV)](data/flare-monitor-monthly.csv) · [By site (CSV)](data/flare-monitor-sites.csv) |
| Coastline change at six coastal sites | Sea turned land and land turned sea per year at Ras Al-Khair, Dammam–Al Khobar, Jubail, Jeddah, Port of NEOM and Shura Island, with scene dates and site totals | 2017 – 2026 | [By year (CSV)](data/coastal-change-2017-2026.csv) · [Sites (CSV)](data/coastal-change-sites-2017-2026.csv) |
| Solar plant build-out | Panel array area per year at Sakaka, Sudair and Al Shuaibah PV, with capacities and MW per km² | 2018 – 2026 | [By year (CSV)](data/solar-plants-2018-2026.csv) · [Plants (CSV)](data/solar-plants-sites.csv) |
| Irrigated desert farmland | Cropped area under centre pivots per year at Al Jouf, Tabuk and Wadi Ad-Dawasir, with fields abandoned and new | 2017 – 2026 | [By year (CSV)](data/desert-farms-2017-2026.csv) · [Sites (CSV)](data/desert-farms-sites.csv) |
| The Line earthworks | Ground changed within 2 km of NEOM's The Line, per summer and segment, since 2020 and since the summer before | 2019 – 2026 | [By summer (CSV)](data/the-line-earthworks-2019-2026.csv) · [Segments (CSV)](data/the-line-segments.csv) |
| Dam reservoirs | Monthly water surface of five large reservoirs in western Saudi Arabia (Bisha, Hali, Rabigh, Baysh, Wadi Jazan) | 2017 – 2026 | [Monthly (CSV)](data/dam-reservoirs-monthly-2017-2026.csv) · [Sites (CSV)](data/dam-reservoirs-sites.csv) |
| Palm oases | Green cover per year at the Al-Ahsa, Qatif and AlUla oases, with land lost and new | 2017 – 2026 | [By year (CSV)](data/palm-oases-2017-2026.csv) · [Oases (CSV)](data/palm-oases-sites.csv) |
| City ground works | Ground changed per summer in Riyadh, Jeddah, the Dammam metro area, Madinah and Makkah, since 2018 and since the summer before | 2018 – 2026 | [By summer (CSV)](data/urban-ground-works-2018-2026.csv) · [Boxes (CSV)](data/urban-ground-works-boxes.csv) |
| Yanbu port surface anomaly | Share of water flagged by a near-infrared surface-film test around the 1 Oct 2022 leak at King Fahd Industrial Port, plus Sentinel-1 radar checks | Sep – Oct 2022 | [CSV](data/yanbu-port-2022-surface-anomaly.csv) |
| Tarut Bay shore vegetation (mangroves) | Green shore vegetation and dense canopy area per year, for all of Tarut Bay and for four shores | Oct–Dec 2019 – Oct–Dec 2026 | [CSV](data/tarut-bay-shore-vegetation-2019-2026.csv) |
| Red Sea shore vegetation (mangroves) | Green shore vegetation and dense canopy area per year at six sites from Yanbu to the Farasan Islands, with scene dates, site boxes and change totals | Oct–Dec 2019 – Oct–Dec 2026 | [By year (CSV)](data/red-sea-shore-vegetation-2019-2026.csv) · [Sites (CSV)](data/red-sea-sites-2019-2026.csv) |

## Key findings

- **Eastern Province gas flares (2025–2026).** 23 flare sites were active in at least half of the clear monthly Sentinel-2 scenes: 2 at Abqaiq, 4 at Ras Tanura and 17 in Jubail Industrial City. Abqaiq's two flares appeared in 23 of 23 and 19 of 23 months. Method: [flare detection](methods/flare-detection.md).
- **Yanbu port leak (1 Oct 2022).** In a Sentinel-2 image taken in the same hour as the reported leak, 14.0% of the water near the port was flagged, against 4.7% five days earlier. Sentinel-1 radar scenes on 30 Sep and 12 Oct showed no dark slick, so the signal fits a short-lived surface film but does not prove oil. Method: [surface-film test](methods/yanbu-surface-film.md).
- **Tarut Bay and Red Sea mangroves (2019–2026).** Green shore vegetation, mostly grey mangrove, grew from 2.86 to 5.42 km², and dense canopy from 1.22 to 3.24 km². The largest gains are on Tarut Island's north shore, Ras Tanura's south shore and the Safwa coast, which fits the known planting programmes. Method: [Tarut Bay mangroves](methods/tarut-bay-mangroves.md).
- **Red Sea mangroves (2019–2026).** At six sites from Yanbu to the Farasan Islands, green shore vegetation averaged 10.53 km² in 2019–20 and 11.25 km² in 2025–26, inside the year-to-year tide noise. Rabigh's Khor Al-Kharrar is the clear gain: dense canopy rose from 0.62 to 0.88 km². Method: [Red Sea mangroves](methods/red-sea-mangroves.md). Case study: [tayf.space/case-studies/red-sea-mangroves](https://tayf.space/case-studies/red-sea-mangroves/).
- **Land from the sea (2017–2026).** About 16 km² of sea became land at six Saudi coastal sites between 2017–18 and 2025–26: 7.9 km² on the Dammam–Al Khobar coast, 4.8 km² at the Ras Al-Khair maritime complex (mostly 2018–19), 1.6 km² at Shura Island, and 0.8 km² each on the Jubail and Jeddah coasts. Port of NEOM dug a new 1.15 km² basin in 2023–25. Method: [coastal reclamation](methods/coastal-reclamation.md). Case study: [tayf.space/case-studies/coastal-reclamation](https://tayf.space/case-studies/coastal-reclamation/).
- **Solar plants from space (2018–2026).** The panel arrays of Sakaka (300 MW), Sudair (1.5 GW) and Al Shuaibah (2.66 GW) cover about 64.5 km², almost all built from 2023; the timing matches each plant's commissioning. Method: [solar plants](methods/solar-plants.md). Case study: [tayf.space/case-studies/solar-plants](https://tayf.space/case-studies/solar-plants/).
- **Desert farms from space (2017–2026).** Cropped land under centre pivots at Al Jouf, Tabuk and Wadi Ad-Dawasir fell about 22%, from 627 km² (2017–18) to 489 km² (2025–26), with Al Jouf down 36%; the drop follows the green fodder ban of November 2018. Qassim is the exception, up 17%. Method: [desert farms](methods/desert-farms.md). Case study: [tayf.space/case-studies/desert-farms/](https://tayf.space/case-studies/desert-farms/).
- **The Line from space (2019–2026).** About 32 km² of ground works along a straight 150 km line from the Gulf of Aqaba coast, peaking in 2022–23; new works inland fell to the noise level between summer 2024 and summer 2025, before reports in late 2025 that work had ceased. Method: [The Line earthworks](methods/the-line-earthworks.md). Case study: [tayf.space/case-studies/the-line-earthworks/](https://tayf.space/case-studies/the-line-earthworks/).
- **Dam reservoirs from space (2017–2026).** In 2026 the Baysh and Wadi Jazan reservoirs held about half their 2017–2020 water surface; Rabigh's lake grew after the rains of late 2018 and late 2022; Bisha stayed close to full. Method: [dam reservoirs](methods/dam-reservoirs.md). Case study: [tayf.space/case-studies/dam-reservoirs/](https://tayf.space/case-studies/dam-reservoirs/).
- **Palm oases from space (2017–2026).** Green cover held at Al-Ahsa (87.9 to 90.1 km²) and Qatif (34.2 to 36.9 km²), with losses and gains of about 3 km² each, while AlUla grew 34%. Method: [palm oases](methods/palm-oases.md). Case study: [tayf.space/case-studies/palm-oases/](https://tayf.space/case-studies/palm-oases/).
- **City ground works (2018–2026).** About 318 km² of ground changed around Riyadh since 2018, with the yearly rate jumping to 97 km² in 2024–25, mostly in the north; 148 km² in Jeddah (peak 2022–23, the district clearances), 99 km² around Dammam, Khobar and Dhahran, 61 km² in Madinah and 24 km² in Makkah. Method: [ground works](methods/riyadh-dammam-ground-works.md). Case study: [tayf.space/case-studies/riyadh-dammam-ground-works/](https://tayf.space/case-studies/riyadh-dammam-ground-works/).

## How to cite

Zainaddin, A. (2026). *Tayf Open Data, release 0.3: gas flares of the Eastern Province (2025–2026), the Yanbu port surface anomaly (2022) and Tarut Bay and Red Sea mangroves (2019–2026).* Tayf. [doi:10.5281/zenodo.25005857](https://doi.org/10.5281/zenodo.25005857). See [CITATION.cff](CITATION.cff).

## Licence

Data and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT. Contains modified Copernicus Sentinel data (2019–2026).

## Contact

Ahmed Zainaddin · [ahmadxgpx@gmail.com](mailto:ahmadxgpx@gmail.com) · [LinkedIn](https://www.linkedin.com/in/ahmed-zainaddin)
