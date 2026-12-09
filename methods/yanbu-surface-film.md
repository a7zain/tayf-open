# Method: surface-film anomaly at Yanbu port, October 2022

Ahmed Zainaddin · Tayf Open Data · release 0.1 · 8 December 2026

## Event

A leak was reported at King Fahd Industrial Port, Yanbu, on 1 October 2022 at about 11:00 local time. Sentinel-2 passed over the port at 11:13 local time the same day.

## Optical test (Sentinel-2 L2A)

1. Water pixels: near-infrared reflectance (B8) below 0.07.
2. A water pixel is flagged when its near-infrared value differs from the median of its 61 × 61 pixel neighbourhood by more than 15%. Thin surface films change near-infrared reflectance compared with clean water around them.
3. The measure is the share of water pixels in the port area that are flagged.

| Date | Share of water flagged |
| --- | --- |
| 26 Sep 2022 (baseline) | 4.7% |
| 1 Oct 2022 (day of the leak) | 14.0% |
| 6 Oct 2022 | 8.8% |
| 11 Oct 2022 | 9.6% |

## Radar check (Sentinel-1 RTC, Planetary Computer)

Oil damps small waves and shows as a dark patch in radar. The median VV backscatter of the sea was −14.8 dB on 30 Sep and −15.3 dB on 12 Oct 2022, and neither scene showed a dark slick. No radar scene was taken on 1 October itself.

## Conclusion

The optical signal fits a short-lived surface film on the day of the leak. The data cannot prove the film was oil.

## Code

`code/tayf_case01_yanbu.py`
