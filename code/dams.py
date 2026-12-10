"""Case Study 09 (first pass): water in Saudi dam reservoirs from Sentinel-2 L2A, 2017-2026.
Author: Ahmed Zainaddin (Tayf).
Per site: a wide box around the dam's approximate location. All scenes with cloud < 10% on the best tile,
up to three per month (the clearest), read at 60 m. Water: MNDWI = (green - SWIR1) / (green + SWIR1) > 0, or SWIR1 below 0.06. The second test catches very muddy
flood water, which is bright in green but still dark in SWIR1 and can fail MNDWI.
The reservoir is the largest group of pixels that are water in at least 5% of the scenes and does not touch
the box edge (which drops the sea and rivers running out of the box). Its outline is grown by 120 m.
For each scene whose valid pixels cover at least 90% of that outline, and where the scene classification
(SCL) marks under 5% of the outline as cloud, cloud shadow or cirrus, the water area inside it is recorded. Single scenes sometimes miss most of the water, so each month's
value is the largest of its usable scenes.
Najran Valley Dam was in the first pass but its box held no reservoir, so it is left out.
Usage: python dams.py site <i>"""
import sys, json, time, collections, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

SITES = {  # wide boxes, lon_min, lat_min, lon_max, lat_max
    "King Fahd Dam, Wadi Bisha":  [42.40, 19.45, 42.85, 19.90],
    "Baysh Dam":                  [42.55, 17.35, 43.05, 17.85],
    "Wadi Jazan Dam":             [42.60, 16.80, 43.10, 17.25],
    "Hali Dam":                   [41.30, 18.55, 41.80, 19.05],
    "Rabigh Dam":                 [39.20, 22.70, 39.65, 23.10],
}
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
PX = 60

def rd(href, bbox, shape):
    for k in range(3):
        try: return read(href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        except Exception as e: err = e; time.sleep(3)
    raise err

def run(i):
    name, bbox = list(SITES.items())[i]
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime="2017-01-01/2026-11-30",
                          query={"eo:cloud_cover": {"lt": 10}}, max_items=3000).items())
    its = [it for it in its if it.assets["swir16"].href.startswith("http")]
    from shapely.geometry import shape as shp, box
    B = box(*bbox); cov = collections.defaultdict(list)
    for it in its: cov[it.properties.get("s2:mgrs_tile") or it.id.split("_")[1]].append(shp(it.geometry).intersection(B).area / B.area)
    tile = max(cov, key=lambda t: (round(np.median(cov[t]), 1), len(cov[t])))
    print(name, "tiles", {t: (round(float(np.median(c)), 2), len(c)) for t, c in cov.items()}, "->", tile, flush=True)
    month = collections.defaultdict(list); seen = set()
    for it in sorted([it for it in its if (it.properties.get("s2:mgrs_tile") or it.id.split("_")[1]) == tile], key=lambda i: i.properties["eo:cloud_cover"]):
        k = it.datetime.strftime("%Y-%m"); d = it.datetime.date()
        if len(month[k]) < 3 and d not in seen: month[k].append(it); seen.add(d)
    W = int((bbox[2] - bbox[0]) * 111320 * np.cos(np.radians((bbox[1] + bbox[3]) / 2)) / PX); H = int((bbox[3] - bbox[1]) * 110570 / PX)
    dates, M, V, CL = [], [], [], []
    for k, it in sorted(((k, it) for k in month for it in month[k]), key=lambda x: (x[0], x[1].datetime)):
        try:
            g = rd(it.assets["green"].href, bbox, (H, W)); s = rd(it.assets["swir16"].href, bbox, (H, W))
            scl = np.rint(rd(it.assets["scl"].href, bbox, (H, W)) * 1e4).astype(int)
        except Exception as e: print("skip", it.id, str(e)[:60], flush=True); continue
        v = (g > 0) & (s > 0)
        with np.errstate(invalid="ignore", divide="ignore"): w = v & (((g - s) / (g + s) > 0) | (s < 0.06))
        dates.append(it.datetime.date().isoformat()); M.append(w); V.append(v); CL.append(np.isin(scl, [3, 8, 9, 10]))
        print(k, round(w.sum() * PX * PX / 1e6, 2), flush=True)
    M = np.array(M); V = np.array(V)
    freq = M.sum(0) / np.maximum(V.sum(0), 1)
    lab, n = ndimage.label(freq >= 0.05)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    best = max([j for j in range(1, n + 1) if j not in edge], key=lambda j: sizes[j - 1], default=None)
    out = dict(site=name, bbox=bbox, tile=tile, pixel_m=PX, scenes=len(dates), series=[])
    if best is None: print("no reservoir found"); json.dump(out, open(f"dam_{i}.json", "w"), indent=1); return
    res = ndimage.binary_dilation(lab == best, iterations=2)
    ys, xs = np.where(res)
    out["reservoir_bbox"] = [round(bbox[0] + (xs.min()) * (bbox[2] - bbox[0]) / W, 4), round(bbox[3] - (ys.max() + 1) * (bbox[3] - bbox[1]) / H, 4),
                             round(bbox[0] + (xs.max() + 1) * (bbox[2] - bbox[0]) / W, 4), round(bbox[3] - ys.min() * (bbox[3] - bbox[1]) / H, 4)]
    out["outline_km2"] = round(res.sum() * PX * PX / 1e6, 2)
    best_m = {}
    for d, w, v, cl in zip(dates, M, V, CL):
        if (v & res).sum() / res.sum() < 0.9 or (cl & res).sum() / res.sum() > 0.05: continue
        a = round((w & res).sum() * PX * PX / 1e6, 3); out["scenes_used"] = out.get("scenes_used", []) + [[d, a]]
        if a >= best_m.get(d[:7], [None, -1])[1]: best_m[d[:7]] = [d, a]
    out["series"] = [best_m[k] for k in sorted(best_m)]
    json.dump(out, open(f"dam_{i}.json", "w"), indent=1)
    np.savez_compressed(f"dam_{i}_maps.npz", freq=freq.astype("f4"), reservoir=res)
    fig, ax = plt.subplots(1, 2, figsize=(15, 6), gridspec_kw=dict(width_ratios=[1, 1.6]))
    ax[0].imshow(freq, cmap="Blues", vmin=0, vmax=0.6); ax[0].contour(res, [0.5], colors="r", linewidths=0.8); ax[0].set_title(f"{name}: share of scenes with water")
    s = out["series"]; ax[1].plot([np.datetime64(r[0]) for r in s], [r[1] for r in s], "-o", ms=3); ax[1].set_ylabel("km² water"); ax[1].set_title(f"outline {out['outline_km2']} km², {len(s)} scenes")
    fig.tight_layout(); fig.savefig(f"dam_{i}.png", dpi=80)
    print(json.dumps(out)[:1500])

if __name__ == "__main__":
    run(int(sys.argv[2]))
