"""Case Study 06 (first pass): build-out of Saudi utility solar plants from Sentinel-2 L2A.
Author: Ahmed Zainaddin (Tayf).
PV arrays are dark across the short-wave infrared, while the desert around them is bright.
Per site and year (2018-2026): median of up to six clearest scenes (cloud < 5%) that fully cover the box.
A pixel is 'new dark surface' in a year when its median red reflectance (B04) is below 65% of its value
in the base year (the first year) and SWIR-1 (B11) has not risen (below 90% of base). On Saudi sand, PV
arrays darken the visible strongly but SWIR-1 only by 10-25%, so the red band carries the test. Patches under 5 ha are dropped.
The plant footprint is the union of new dark surface in the last two years (both years required).
Area per year is counted inside that footprint, which shows when the arrays were laid down.
Usage: python solar.py site <i>"""
import sys, json, time, collections, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

SITES = {  # lon_min, lat_min, lon_max, lat_max (boxes around published plant coordinates)
    "Sakaka PV (300 MW)":             [40.03, 29.67, 40.17, 29.79],
    "Sudair PV (1,500 MW)":           [45.52, 25.63, 45.78, 25.86],
    "Al Shuaibah PV (2,660 MW)":      [39.45, 20.66, 39.72, 20.90],
}
YEARS = list(range(2018, 2027))
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def rd(href, bbox, shape=None):
    for k in range(3):
        try: return read(href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        except Exception as e: err = e; time.sleep(3)
    raise err

def items(bbox, y):
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-01-01/{y}-12-31",
                          query={"eo:cloud_cover": {"lt": 5}}, max_items=300).items())
    by = collections.defaultdict(list)
    for i in its:
        if i.assets["swir16"].href.startswith("http"): by[i.properties.get("s2:mgrs_tile") or i.id.split("_")[1]].append(i)
    return by

def composite(bbox, its, shape, n=6):
    seen = set(); S = []; N = []; rgb = None; used = []
    for it in sorted(its, key=lambda i: i.properties["eo:cloud_cover"]):
        d = it.datetime.date()
        if d in seen: continue
        try: s = rd(it.assets["swir16"].href, bbox, shape)
        except Exception as e: print("skip", it.id, str(e)[:60], flush=True); continue
        if (s > 0).mean() < 0.75: continue   # box may straddle a tile edge; uncovered pixels stay NaN
        try: nn = rd(it.assets["red"].href, bbox, shape)   # stored as N: red band (PV arrays darken the visible most)
        except Exception: continue
        seen.add(d); S.append(np.where(s > 0, s, np.nan)); N.append(np.where(nn > 0, nn, np.nan)); used.append(d.isoformat())
        if rgb is None:
            r, g, b = (rd(it.assets[k].href, bbox, shape) for k in ("red", "green", "blue"))
            rgb = (np.clip(np.dstack([r, g, b]) / 0.45, 0, 1) ** 0.9 * 255).astype("u1")
        if len(used) == n: break
    if len(used) < 3: return None
    return dict(dates=sorted(used), swir=np.nanmedian(S, 0), nir=np.nanmedian(N, 0), rgb=rgb)

def clean(m, min_px=500):
    lab, n = ndimage.label(m)
    if n == 0: return m
    s = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= min_px)[0])

def run(i):
    name, bbox = list(SITES.items())[i]
    by_year = {y: items(bbox, y) for y in YEARS}
    from shapely.geometry import shape as shp, box
    B = box(*bbox); score = {}
    for t in set().union(*[set(b) for b in by_year.values()]):   # best coverage of the box in its worst year, then most scenes
        cov = [max([shp(i.geometry).intersection(B).area / B.area for i in b.get(t, [])] or [0]) for b in by_year.values()]
        score[t] = (round(min(cov), 2), min(len(b.get(t, [])) for b in by_year.values()))
    print("tiles", score, flush=True)
    tile = max(score, key=score.get)
    shape = rd(by_year[YEARS[-1]][tile][0].assets["nir"].href, bbox).shape
    print(name, "tile", tile, "shape", shape, flush=True)
    C = {}
    for y in YEARS:
        c = composite(bbox, by_year[y].get(tile, []), shape)
        if c is None: print(name, y, "too few scenes", flush=True); continue
        C[y] = c; print(name, y, c["dates"], flush=True)
    ys = sorted(C); b = C[ys[0]]["swir"]
    bn = C[ys[0]]["nir"]   # red band
    dark = {y: clean((C[y]["nir"] < 0.65 * bn) & (C[y]["swir"] < 0.9 * b)) for y in ys}
    lp = {y: [round(float(np.nanpercentile(C[y]["nir"] / bn, q)), 3) for q in (1, 5, 20, 50)] for y in ys}
    print("red ratio percentiles 1/5/20/50:", lp, flush=True)
    plant = clean(dark[ys[-1]] & dark[ys[-2]])
    out = dict(site=name, bbox=bbox, tile=tile, base_year=ys[0], plant_km2=round(plant.sum() / 1e4, 3), years={})
    for y in ys:
        out["years"][y] = dict(dates=C[y]["dates"], dark_in_plant_km2=round((dark[y] & plant).sum() / 1e4, 3),
                               new_dark_km2=round(dark[y].sum() / 1e4, 3))
    slug = name.split(" (")[0].replace(" ", "_")
    json.dump(out, open(f"pv_{slug}.json", "w"), indent=1)
    np.savez_compressed(f"pv_{slug}_maps.npz", plant=plant, rgb_first=C[ys[0]]["rgb"][::2, ::2], rgb_last=C[ys[-1]]["rgb"][::2, ::2],
                        **{f"dark_{y}": dark[y] for y in ys})
    fig, ax = plt.subplots(1, 3, figsize=(18, 6.5))
    ax[0].imshow(C[ys[0]]["rgb"]); ax[0].set_title(f"{name}: {ys[0]}")
    ax[1].imshow(C[ys[-1]]["rgb"]); ax[1].set_title(f"{ys[-1]}")
    first = np.full(plant.shape, np.nan)
    for y in reversed(ys): first[dark[y] & plant] = y
    im = ax[2].imshow(first, cmap="viridis", vmin=ys[0], vmax=ys[-1]); plt.colorbar(im, ax=ax[2], shrink=0.7)
    ax[2].set_title(f"year first seen dark (plant {out['plant_km2']} km²)")
    for a in ax: a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); fig.savefig(f"pv_{slug}.png", dpi=90)
    print(json.dumps(out)[:2500])

if __name__ == "__main__":
    run(int(sys.argv[2]))
