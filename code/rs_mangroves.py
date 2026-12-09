"""Case Study 04 (first pass): Red Sea coast mangroves of Saudi Arabia, Sentinel-2 L2A.
Author: Ahmed Zainaddin (Tayf). Same method as Case Study 03 (Tarut Bay), run per site:
Oct-Dec median of the clearest dates, fixed sea from NDWI, persistent green (NDVI>0.3 in >=60% of scenes)
within 1 km of the sea and touching the shore. One MGRS tile per site (the one with the most clear dates),
so every year of a site sits on the same grid.
Usage: python rs_mangroves.py scout   -> 2026 only, quick-look PNG per site
       python rs_mangroves.py change  -> 2019 and 2026 per site, areas + change maps"""
import sys, json, collections, numpy as np, pystac_client
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

SITES = {  # lon_min, lat_min, lon_max, lat_max (generous boxes; the shore mask finds the stands)
    "Yanbu north coast":        [37.85, 24.05, 38.25, 24.35],
    "Rabigh, Khor Al-Kharrar":  [38.75, 22.75, 39.10, 23.10],
    "Al Lith coast":            [40.05, 19.95, 40.45, 20.35],
    "Al Qunfudhah coast":       [40.95, 18.90, 41.35, 19.30],
    "Jazan coast":              [42.40, 16.75, 42.80, 17.15],
    "Farasan Islands":          [41.70, 16.50, 42.20, 16.95],
}
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def pick(bbox, y, n=5):
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-10-01/{y}-12-31",
                          query={"eo:cloud_cover": {"lt": 10}}).items())
    by = collections.defaultdict(list)
    for i in its: by[i.properties.get("s2:mgrs_tile") or i.id.split("_")[1]].append(i)
    return by

def choose_tile(bbox):
    a, b = pick(bbox, 2019), pick(bbox, 2026)
    score = {t: min(len(a.get(t, [])), len(b.get(t, []))) - 0.05 * np.mean([i.properties.get("s2:nodata_pixel_percentage", 0) for i in a.get(t, []) + b.get(t, [])] or [100])
             for t in set(a) | set(b)}
    return max(score, key=score.get)

def composite(bbox, tile, y, n=5):
    its = sorted(pick(bbox, y).get(tile, []), key=lambda i: i.properties["eo:cloud_cover"])[:n]
    shape = None; G = []; R = []; N = []
    for it in its:
        g = read(it.assets["green"].href, bbox, out_shape=shape)[0].astype("f4"); shape = g.shape
        r = read(it.assets["red"].href, bbox, out_shape=shape)[0].astype("f4")
        nn = read(it.assets["nir"].href, bbox, out_shape=shape)[0].astype("f4")
        for arr, L in ((g, G), (r, R), (nn, N)): L.append(np.where(arr > 0, arr * 1e-4, np.nan))
    G, R, N = map(np.stack, (G, R, N)); S = N + R
    nd = np.where(S > 0.02, (N - R) / np.where(S > 0.02, S, 1), np.nan)
    ndwi = (G - N) / (G + N + 1e-6)
    return dict(dates=[i.datetime.date().isoformat() for i in its], ndvi_med=np.nanmedian(nd, 0), ndvi_all=nd,
                water=np.nanmean(np.where(np.isfinite(ndwi), ndwi > 0, np.nan), 0),
                rgb=np.dstack([np.nanmedian(R, 0), np.nanmedian(G, 0), np.nanmedian(N, 0)]))

def sea_of(wf):
    water = wf >= 0.5; lab, n = ndimage.label(water)
    sizes = ndimage.sum(water, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(sizes >= 20000)[0])

def shore_green(c, sea):
    allnd = np.nan_to_num(c["ndvi_all"])
    green = (c["ndvi_med"] > 0.3) & ((allnd > 0.3).mean(0) >= 0.6) & ~sea
    green &= ndimage.binary_dilation(sea, iterations=100)
    green = ndimage.binary_opening(green, np.ones((2, 2)))
    shore = ndimage.binary_dilation(sea, iterations=30)
    lab, n = ndimage.label(green, np.ones((3, 3)))
    touch = np.unique(lab[shore & green]); touch = touch[touch > 0]
    s = ndimage.sum(green, lab, range(1, n + 1))
    return np.isin(lab, [t for t in touch if s[t - 1] >= 10])

def run_site(name, bbox, years):
    tile = choose_tile(bbox); C = {y: composite(bbox, tile, y) for y in years}
    sea = sea_of(np.nanmedian(np.stack([C[y]["water"] for y in years]), 0))
    zone = np.zeros_like(sea)
    for y in years: zone |= shore_green(C[y], sea)
    zone = ndimage.binary_closing(zone, np.ones((3, 3))) & ~sea
    out = dict(site=name, bbox=bbox, tile=tile, zone_km2=round(zone.sum() / 1e4, 3), years={})
    veg = {}
    for y in years:
        a = np.nan_to_num(C[y]["ndvi_all"]); nd = C[y]["ndvi_med"]
        v = zone & (nd > 0.3) & ((a > 0.3).mean(0) >= 0.6); veg[y] = v
        out["years"][y] = dict(scenes=C[y]["dates"], veg_km2=round(v.sum() / 1e4, 3), dense_km2=round((v & (nd > 0.45)).sum() / 1e4, 3))
    # quick-look: false colour of the last year with green-shore outline
    y = years[-1]; fc = C[y]["rgb"][..., [2, 0, 1]]; fc = np.clip(fc / np.nanpercentile(fc, 98), 0, 1)
    fig, ax = plt.subplots(1, 2 if len(years) > 1 else 1, figsize=(14 if len(years) > 1 else 8, 7)); ax = np.atleast_1d(ax)
    ax[0].imshow(np.nan_to_num(fc)); ax[0].contour(zone, [0.5], colors="cyan", linewidths=0.6)
    ax[0].set_title(f"{name}: false colour {y}, study zone in cyan"); ax[0].axis("off")
    if len(years) > 1:
        a0, a1 = veg[years[0]], veg[years[-1]]
        m = np.zeros(zone.shape + (3,)); m[:] = 0.92; m[sea] = (0.75, 0.84, 0.9)
        m[a0 & a1] = (0.05, 0.36, 0.25); m[a1 & ~a0] = (0.2, 0.8, 0.75); m[a0 & ~a1] = (0.85, 0.2, 0.15)
        ax[1].imshow(m); ax[1].set_title(f"stable / new / lost, {years[0]} to {years[-1]}"); ax[1].axis("off")
    fig.tight_layout(); fig.savefig(f"rs_{name.split(',')[0].replace(' ', '_')}.png", dpi=90); plt.close(fig)
    print(json.dumps(out), flush=True)
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scout"
    years = [2026] if mode == "scout" else [2019, 2026]
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda kv: run_site(kv[0], kv[1], years), SITES.items()))
    json.dump(res, open(f"rs_{mode}.json", "w"), indent=1)
