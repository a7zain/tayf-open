"""Tayf Case Study 01 — Yanbu port spill, 1 Oct 2022.

Reproduces the surface-film anomaly scores and radar check.
Data: Sentinel-2 L2A (Element 84 Earth Search) and Sentinel-1 RTC (Microsoft Planetary Computer), both free.
Requires: pystac-client, planetary-computer, rasterio, fsspec, aiohttp, scipy, numpy.
"""
import numpy as np
import fsspec, rasterio
import planetary_computer as pc
from pystac_client import Client
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
from scipy.ndimage import median_filter

WINDOW = [38.14, 23.925, 38.27, 23.995]          # lon/lat box NW of the port jetties
S2_DATES = "2022-09-25/2022-10-12"
S1_DATES = "2022-09-20/2022-10-15"
WATER_NIR_MAX = 700                               # L2A reflectance x10000; above this is land
ANOMALY_THRESHOLD = 0.15                          # |pixel - local median| / local median
fs = fsspec.filesystem("https")


def read_window(href, bbox):
    """Range-read only the window of a cloud-optimised GeoTIFF."""
    src = rasterio.open(href, opener=fs.open)
    b = transform_bounds("EPSG:4326", src.crs, *bbox)
    arr = src.read(1, window=from_bounds(*b, src.transform), boundless=True, fill_value=0)
    return arr.astype("float32")


def nir_anomaly_share(nir):
    """Share of water pixels whose NIR differs from the local (61 px) median by more than the threshold."""
    water = (nir > 0) & (nir < WATER_NIR_MAX)
    background = median_filter(nir, size=61)
    anomaly = (nir - background) / np.maximum(background, 1)
    return float(np.mean(np.abs(anomaly[water]) > ANOMALY_THRESHOLD))


def optical():
    cat = Client.open("https://earth-search.aws.element84.com/v1")
    items = [i for i in cat.search(collections=["sentinel-2-l2a"], bbox=WINDOW, datetime=S2_DATES).items()
             if "37QDG" in i.id]
    for it in sorted(items, key=lambda i: i.datetime):
        share = nir_anomaly_share(read_window(it.assets["nir"].href, WINDOW))
        print(f"{it.datetime:%Y-%m-%d}  Sentinel-2  flagged water: {100 * share:.1f}%")


def radar():
    cat = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=pc.sign_inplace)
    mosaics = {}
    for it in cat.search(collections=["sentinel-1-rtc"], bbox=WINDOW, datetime=S1_DATES).items():
        d = f"{it.datetime:%Y-%m-%d}"
        v = read_window(it.assets["vv"].href, WINDOW)
        mosaics[d] = v if d not in mosaics else np.where(mosaics[d] > 0, mosaics[d], v)
    for d, v in sorted(mosaics.items()):
        db = 10 * np.log10(v[v > 0])
        sea = db < -14
        print(f"{d}  Sentinel-1 VV  sea median {np.median(db[sea]):.1f} dB, dark (<-22 dB) share {100 * np.mean(db[sea] < -22):.1f}%")


if __name__ == "__main__":
    optical()
    radar()
