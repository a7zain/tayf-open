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
    """The tile whose footprint covers most of the box, then the one with the most clear dates."""
    from shapely.geometry import shape, box
    B = box(*bbox); a, b = pick(bbox, 2019), pick(bbox, 2026); score = {}
    for t in set(a) | set(b):
        its = a.get(t, []) + b.get(t, [])
        cov = max(shape(i.geometry).intersection(B).area / B.area for i in its)
        score[t] = (round(cov, 2), min(len(a.get(t, [])), len(b.get(t, []))))
    print("tiles", score, flush=True)
    return max(score, key=score.get)

def composite(bbox, tile, y, n=5):
    """Low-memory composite: per scene keep NDVI (float16) and a water flag; RGB from the clearest scene only."""
    seen = set(); its = []
    for i in sorted(pick(bbox, y).get(tile, []), key=lambda i: i.properties["eo:cloud_cover"]):
        d = i.datetime.date()
        if d not in seen: seen.add(d); its.append(i)   # Earth Search can list one date twice (reprocessed); keep one
    its = its[:n]
    shape = None; ND = []; W = None; V = None; rgb = None
    for k, it in enumerate(its):
        g = read(it.assets["green"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4; shape = g.shape
        r = read(it.assets["red"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        nn = read(it.assets["nir"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        ok = (g > 0) & (r > 0) & (nn > 0); S = nn + r
        nd = np.where(ok & (S > 0.02), (nn - r) / np.where(S > 0.02, S, 1), np.nan).astype("f2")
        wet = ok & ((g - nn) / (g + nn + 1e-6) > 0)
        W = wet.astype("u1") if W is None else W + wet; V = ok.astype("u1") if V is None else V + ok
        ND.append(nd)
        if k == 0: rgb = np.dstack([r, g, nn]).astype("f2")
        del g, r, nn, S, ok, wet
    ND = np.stack(ND)
    return dict(dates=[i.datetime.date().isoformat() for i in its], ndvi_med=np.nanmedian(ND.astype("f4"), 0), ndvi_all=ND,
                water=np.where(V > 0, W / np.maximum(V, 1), np.nan), valid=V, rgb=rgb.astype("f4"))

EXCLUDE = {  # lon_min, lat_min, lon_max, lat_max: salt pans and aquaculture ponds, not shore vegetation
    "Al Lith coast": [[40.05, 20.17, 40.24, 20.35]],
}
MIN_VALID = 3   # a pixel must be seen (inside the image, not cloud-masked) in at least 3 of the 5 scenes

def sea_of(wf):
    water = wf >= 0.5; lab, n = ndimage.label(water)
    sizes = ndimage.sum(water, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(sizes >= 20000)[0])

def persistent(c):
    """Green in at least 60% of the scenes that actually saw the pixel (not of all scenes),
    so pixels near an image edge are not counted as lost."""
    nd = np.nan_to_num(c["ndvi_all"].astype("f4"))
    seen = np.isfinite(c["ndvi_all"].astype("f4")).sum(0)
    frac = (nd > 0.3).sum(0) / np.maximum(seen, 1)
    return (c["ndvi_med"] > 0.3) & (frac >= 0.6) & (seen >= MIN_VALID)

def excluded(name, bbox, shape):
    m = np.zeros(shape, bool); H, W = shape
    for x0, y0, x1, y1 in EXCLUDE.get(name, []):
        c0 = int((x0 - bbox[0]) / (bbox[2] - bbox[0]) * W); c1 = int((x1 - bbox[0]) / (bbox[2] - bbox[0]) * W)
        r0 = int((bbox[3] - y1) / (bbox[3] - bbox[1]) * H); r1 = int((bbox[3] - y0) / (bbox[3] - bbox[1]) * H)
        m[max(r0, 0):r1, max(c0, 0):c1] = True
    return m

def shore_green(c, sea, excl):
    green = persistent(c) & ~sea & ~excl
    green &= ndimage.binary_dilation(sea, iterations=100)
    ponds = (np.nan_to_num(c["water"]) >= 0.5) & ~sea
    green &= ~ndimage.binary_dilation(ponds, iterations=3)
    green = ndimage.binary_opening(green, np.ones((2, 2)))
    shore = ndimage.binary_dilation(sea, iterations=30)
    lab, n = ndimage.label(green, np.ones((3, 3)))
    touch = np.unique(lab[shore & green]); touch = touch[touch > 0]
    s = ndimage.sum(green, lab, range(1, n + 1))
    return np.isin(lab, [t for t in touch if s[t - 1] >= 10])

def run_site(name, bbox, years):
    tile = choose_tile(bbox); C = {}
    for y in years:
        C[y] = composite(bbox, tile, y); print(name, y, C[y]["dates"], flush=True)
        C[y]["water"] = C[y]["water"].astype("f4")
        if y != years[-1]: C[y].pop("rgb")       # keep memory low: false colour only for the last year
    shape = C[years[0]]["ndvi_med"].shape
    sea = sea_of(np.nanmedian(np.stack([C[y]["water"] for y in years]), 0))
    excl = excluded(name, bbox, shape)
    seen_all = np.logical_and.reduce([C[y]["valid"] >= MIN_VALID for y in years])   # comparable pixels only
    zone = np.zeros(shape, bool)
    for y in years: zone |= shore_green(C[y], sea, excl)
    zone = ndimage.binary_closing(zone, np.ones((3, 3))) & ~sea & ~excl & seen_all
    out = dict(site=name, bbox=bbox, tile=tile, zone_km2=round(zone.sum() / 1e4, 3),
               excluded_boxes=EXCLUDE.get(name, []), years={})
    veg = {}; dense = {}
    for y in years:
        v = zone & persistent(C[y]); veg[y] = v; dense[y] = v & (C[y]["ndvi_med"] > 0.45)
        out["years"][y] = dict(scenes=C[y]["dates"], veg_km2=round(v.sum() / 1e4, 3), dense_km2=round(dense[y].sum() / 1e4, 3))
    e0, e1 = years[:2], years[-2:]          # earliest two vs latest two years, as in Case Study 03
    a0 = dense[e0[0]] | dense[e0[1]] if len(years) > 3 else dense[years[0]]
    a1 = dense[e1[0]] & dense[e1[1]] if len(years) > 3 else dense[years[-1]]
    b0 = dense[e0[0]] & dense[e0[1]] if len(years) > 3 else dense[years[0]]
    b1 = dense[e1[0]] | dense[e1[1]] if len(years) > 3 else dense[years[-1]]
    out["change_dense_km2"] = dict(new=round((a1 & ~a0).sum() / 1e4, 3), stable=round((b0 & b1).sum() / 1e4, 3), lost=round((b0 & ~b1).sum() / 1e4, 3))
    slug = name.split(",")[0].replace(" ", "_")
    y = years[-1]; fc = C[y]["rgb"][..., [2, 0, 1]]; fc = np.clip(fc / np.nanpercentile(fc, 98), 0, 1)
    fig, ax = plt.subplots(1, 2, figsize=(14, 7))
    ax[0].imshow(np.nan_to_num(fc)); ax[0].contour(zone, [0.5], colors="cyan", linewidths=0.6)
    ax[0].set_title(f"{name}: false colour {y}, study zone in cyan"); ax[0].axis("off")
    m = np.zeros(shape + (3,)); m[:] = 0.92; m[sea] = (0.75, 0.84, 0.9); m[~seen_all] = (1, 1, 1)
    m[b0 & b1] = (0.05, 0.36, 0.25); m[a1 & ~a0] = (0.2, 0.8, 0.75); m[b0 & ~b1] = (0.85, 0.2, 0.15)
    ax[1].imshow(m); ax[1].set_title("dense canopy: stable (dark green), new (teal), lost (red)"); ax[1].axis("off")
    fig.tight_layout(); fig.savefig(f"rs_{slug}.png", dpi=90); plt.close(fig)
    np.savez_compressed(f"rs_{slug}_maps.npz", zone=zone, sea=sea, stable=b0 & b1, new=a1 & ~a0, lost=b0 & ~b1)
    json.dump(out, open(f"rs_{slug}.json", "w"), indent=1)
    print(json.dumps(out), flush=True)
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scout"
    names = list(SITES)
    if mode == "years":                      # one site, every year: python rs_mangroves.py years <site index>
        i = int(sys.argv[2]); run_site(names[i], SITES[names[i]], list(range(2019, 2027)))
    else:
        years = [2026] if mode == "scout" else [2019, 2026]
        res = []
        for name in names:
            try: res.append(run_site(name, SITES[name], years))
            except Exception as e: res.append(dict(site=name, error=repr(e))); print(name, "failed:", e, flush=True)
            json.dump(res, open(f"rs_{mode}.json", "w"), indent=1)
