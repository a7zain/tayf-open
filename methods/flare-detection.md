# Method: detecting gas flares with Sentinel-2 short-wave infrared

Ahmed Zainaddin · Tayf Open Data · release 0.1 · 8 December 2026

## Summary

A gas flame emits strongly at 1.6 µm and 2.2 µm, so it shows up in Sentinel-2's B11 and B12 bands even in daytime images. Sunlit ground rarely reflects that much at these wavelengths, and bright roofs or sun glint are bright in near-infrared too, while flames are not. Tayf uses these two facts to mark flare pixels.

## Data

- Copernicus Sentinel-2 Level-2A surface reflectance, read from the Earth Search catalogue (Element 84, AWS).
- Bands B8A (0.86 µm), B11 (1.6 µm) and B12 (2.2 µm), all at 20 m.
- One scene per area per month, January 2025 to November 2026: the least cloudy scene under 20% cloud, preferring scenes that cover the whole area.

| Area | Bounding box (lon/lat, WGS84) |
| --- | --- |
| Abqaiq | 49.60, 25.88 – 49.74, 25.98 |
| Ras Tanura | 50.08, 26.58 – 50.20, 26.72 |
| Jubail Industrial City | 49.40, 26.90 – 49.66, 27.12 |

## Test

A 20 m pixel is hot when all of these hold (reflectance units):

1. B12 > 0.8 and B11 > 0.6
2. B12 > 1.5 × B8A
3. B12 is at least 0.3 above the median of its 9 × 9 neighbourhood

Touching hot pixels form one hot spot. Across all months, a site's detection share is the number of scenes in which it was hot divided by the number of scenes that covered it. A site with a share of at least 0.5 is called persistent.

## Results (release 0.1)

| Area | Persistent sites | All hot spots | Hot spots per full scene |
| --- | --- | --- | --- |
| Abqaiq | 2 | 8 | 1 – 4 |
| Ras Tanura | 4 | 6 | 2 – 9 |
| Jubail Industrial City | 17 | 127 | 20 – 50 |

## Limits

- One daytime image a month (about 10:30 local time). A flare that is off at that moment is missed.
- Counts show activity, not gas volumes.
- Other hot industrial processes, such as furnaces, can pass the same test. This is the likely source of many one-off hot spots in Jubail.
- Sites are not yet matched to named facilities or checked against night-time VIIRS flare detections.

## Code

`code/flare_scan.py` (detection), `code/flare_analyze.py` (persistence and charts), `code/flare_sites.py` (coordinates and site table), `code/rio_range.py` (range reads of cloud-optimised GeoTIFFs).
