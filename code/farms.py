"""Case Study 07 (first pass): irrigated desert farmland (centre pivots) from Sentinel-2 L2A, 2017-2026.
Author: Ahmed Zainaddin (Tayf).
Per site and year: up to 12 of the clearest scenes of the year (cloud < 5%, image covering >= 75% of the box),
spread over the year (at most 2 per month). A pixel is cropped that year when its maximum NDVI over those
scenes is above 0.4 (desert stays below about 0.15; crops under pivots pass 0.5 at peak growth).
Also writes the area cropped in each year and the area cropped in 2017-18 but not in 2025-26 (abandoned)
and the reverse (new). Patches under 1 ha are dropped.
Case Study 10 reuses the same steps for old date-palm oases (OASES below): python farms.py oasis <i>,
which writes oa_* files instead of fm_*.
Usage: python farms.py site <i>"""
import sys, json, time, collections, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

SITES = {  # lon_min, lat_min, lon_max, lat_max
    "Al Jouf, Tabarjal and Basita": [38.05, 30.30, 38.45, 30.62],
    "Tabuk farms":                  [36.45, 28.45, 36.85, 28.75],
    "Wadi Ad-Dawasir":              [44.70, 20.25, 45.10, 20.60],
    "Hail, Al Ghazalah":            [41.30, 26.65, 41.70, 26.95],
}
OASES = {  # old palm oases around towns
    "Al-Ahsa oasis":   [49.45, 25.25, 49.80, 25.55],
    "Qatif oasis":     [49.90, 26.45, 50.10, 26.70],
    "AlUla oasis":     [37.80, 26.50, 38.02, 26.80],
    "Madinah palm groves": [39.50, 24.35, 39.75, 24.60],
}
QASSIM = {  # Case Study 07 extension: Qassim, the largest farming region
    "Qassim west (Buraydah and Unaizah)": [43.55, 26.05, 43.95, 26.40],
    "Qassim east (Al Bukayriyah side)":   [44.05, 26.15, 44.45, 26.50],
}
MODE = sys.argv[1] if len(sys.argv) > 1 else "site"
if MODE == "qassim": SITES = QASSIM
if MODE == "oasis": SITES = OASES
PRE = dict(oasis="oa", qassim="qa").get(MODE, "fm")
YEARS = list(range(2017, 2027))
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def rd(href, bbox, shape=None):
    for k in range(3):
        try: return read(href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        except Exception as e: err = e; time.sleep(3)
    raise err

def items(bbox, y):
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-01-01/{y}-12-31",
                          query={"eo:cloud_cover": {"lt": 5}}, max_items=400).items())
    by = collections.defaultdict(list)
    for i in its:
        if "nir" in i.assets and i.assets["nir"].href.startswith("http"): by[i.properties.get("s2:mgrs_tile") or i.id.split("_")[1]].append(i)
    return by

def choose_tile(bbox, by_year):
    from shapely.geometry import shape as shp, box
    B = box(*bbox); score = {}
    for t in set().union(*[set(b) for b in by_year.values()]):
        cov = [max([shp(i.geometry).intersection(B).area / B.area for i in b.get(t, [])] or [0]) for b in by_year.values()]
        score[t] = (round(min(cov), 2), min(len(b.get(t, [])) for b in by_year.values()))
    print("tiles", score, flush=True)
    return max(score, key=score.get)

def maxndvi(bbox, its, shape, n=12):
    per_month = collections.Counter(); seen = set(); M = None; used = []; rgb = None
    for it in sorted(its, key=lambda i: i.properties["eo:cloud_cover"]):
        d = it.datetime.date()
        if d in seen or per_month[d.month] >= 2: continue
        try: r = rd(it.assets["red"].href, bbox, shape); nn = rd(it.assets["nir"].href, bbox, shape)
        except Exception as e: print("skip", it.id, str(e)[:60], flush=True); continue
        ok = (r > 0) & (nn > 0)
        if ok.mean() < 0.75: continue
        nd = np.where(ok, (nn - r) / (nn + r + 1e-6), np.nan)
        M = nd if M is None else np.fmax(M, nd)
        seen.add(d); per_month[d.month] += 1; used.append(d.isoformat())
        if rgb is None:
            g, b = rd(it.assets["green"].href, bbox, shape), rd(it.assets["blue"].href, bbox, shape)
            rgb = (np.clip(np.dstack([r, g, b]) / 0.4, 0, 1) ** 0.9 * 255).astype("u1")[::2, ::2]
        if len(used) == n: break
    if len(used) < 4: return None
    return dict(dates=sorted(used), ndvi_max=M, rgb=rgb)

def clean(m, min_px=100):
    lab, n = ndimage.label(m)
    if n == 0: return m
    s = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= min_px)[0])

def run(i):
    name, bbox = list(SITES.items())[i]
    by_year = {y: items(bbox, y) for y in YEARS}
    tile = choose_tile(bbox, by_year)
    shape = rd(by_year[YEARS[-1]][tile][0].assets["nir"].href, bbox).shape
    C = {}
    for y in YEARS:
        c = maxndvi(bbox, by_year[y].get(tile, []), shape)
        if c is None: print(name, y, "too few scenes", flush=True); continue
        C[y] = c; print(name, y, len(c["dates"]), "scenes", flush=True)
    ys = sorted(C)
    crop = {y: clean(np.nan_to_num(C[y]["ndvi_max"]) > 0.4) for y in ys}
    a0 = crop[ys[0]] | crop[ys[1]]; a1 = crop[ys[-2]] | crop[ys[-1]]
    b0 = crop[ys[0]] & crop[ys[1]]; b1 = crop[ys[-2]] & crop[ys[-1]]
    out = dict(site=name, bbox=bbox, tile=tile, years={y: dict(dates=C[y]["dates"], cropped_km2=round(crop[y].sum() / 1e4, 2)) for y in ys},
               change_km2=dict(abandoned=round(clean(b0 & ~a1).sum() / 1e4, 2), new=round(clean(b1 & ~a0).sum() / 1e4, 2),
                               kept=round((a0 & a1).sum() / 1e4, 2), period=f"{ys[0]}-{str(ys[1])[2:]} vs {ys[-2]}-{str(ys[-1])[2:]}"))
    slug = name.split(",")[0].replace(" ", "_")
    json.dump(out, open(f"{PRE}_{slug}.json", "w"), indent=1)
    np.savez_compressed(f"{PRE}_{slug}_maps.npz", abandoned=clean(b0 & ~a1), new=clean(b1 & ~a0), kept=a0 & a1,
                        rgb_first=C[ys[0]]["rgb"], rgb_last=C[ys[-1]]["rgb"])
    fig, ax = plt.subplots(1, 3, figsize=(18, 6.5))
    ax[0].imshow(C[ys[0]]["rgb"]); ax[0].set_title(f"{name}: {ys[0]}")
    ax[1].imshow(C[ys[-1]]["rgb"]); ax[1].set_title(f"{ys[-1]}")
    m = np.ones(shape + (3,)) * 0.95; m[a0 & a1] = (0.2, 0.55, 0.3); m[clean(b0 & ~a1)] = (0.8, 0.25, 0.15); m[clean(b1 & ~a0)] = (0.95, 0.7, 0.1)
    ax[2].imshow(m); ax[2].set_title("green kept, red abandoned, yellow new")
    for a in ax: a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); fig.savefig(f"{PRE}_{slug}.png", dpi=90)
    print(json.dumps(out)[:3000])

if __name__ == "__main__":
    run(int(sys.argv[2]))
