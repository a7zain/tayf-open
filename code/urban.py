"""Case Study 11 (first pass): new ground works around Riyadh and Dammam from Sentinel-2 L2A, 2018-2026.
Adapted from line.py (Case Study 08).
Author: Ahmed Zainaddin (Tayf).
Each metro area is split into boxes, one per runner. Per box and summer (May-August), the median of up
to six clearest scenes, read at 20 m. Changed: red (B04) or SWIR-1 (B11) differs by more than 20% from summer
2018 (since 2018) or from the summer before (new). Pixels green (NDVI > 0.3) in any summer are left out, so
farms and parks switching on and off do not count; water (blue >= red) is left out too. Patches under 2 ha
are dropped.
Also records the green area each summer (NDVI > 0.3, patches of at least 2 ha), used for the Green Riyadh check.
Usage: python urban.py site <i>  (or: python urban.py redsea <i>)"""
import sys, json, time, collections, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

SITES = {}
for k, (x0, y0) in enumerate([(46.40, 24.40), (46.70, 24.40), (46.40, 24.80), (46.70, 24.80)]):
    SITES[f"Riyadh {k + 1}"] = [x0, y0, round(x0 + 0.3, 2), round(y0 + 0.4, 2)]
SITES["Dammam, Khobar and Dhahran"] = [49.95, 26.15, 50.25, 26.55]
if len(sys.argv) > 1 and sys.argv[1] == "redsea":   # Case Study 12: Red Sea Global destination, around Red Sea International Airport
    SITES = {"Red Sea coast west": [36.70, 25.30, 36.95, 25.85], "Red Sea coast east": [36.95, 25.30, 37.20, 25.85]}
if len(sys.argv) > 1 and sys.argv[1] == "mines":    # Case Study 12: phosphate mines of the north (Umm Wu'al; wide box for Al Jalamid)
    SITES = {"Umm Wu'al": [39.15, 31.65, 39.55, 32.00], "Al Jalamid (wide search)": [39.60, 31.10, 40.20, 31.60]}
if len(sys.argv) > 1 and sys.argv[1] == "west":     # Case Study 11 extension: Jeddah, Makkah, Madinah
    SITES = {"Jeddah north": [39.08, 21.60, 39.38, 21.90], "Jeddah south": [39.08, 21.30, 39.38, 21.60],
             "Makkah": [39.70, 21.30, 40.00, 21.55], "Madinah": [39.45, 24.35, 39.75, 24.60]}
if len(sys.argv) > 1 and sys.argv[1] == "industry":  # Case Study 12: industrial and economic cities
    SITES = {"Jubail Industrial City": [49.45, 26.85, 49.80, 27.15], "Yanbu Industrial City": [38.00, 23.80, 38.40, 24.15],
             "Ras Al-Khair": [49.05, 27.35, 49.40, 27.65], "King Abdullah Economic City": [38.95, 22.30, 39.25, 22.60]}
YEARS = list(range(2018, 2027)); BASE = 2018
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def rd(href, bbox, shape=None):
    for k in range(3):
        try: return read(href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        except Exception as e: err = e; time.sleep(3)
    raise err

def items(bbox, y):
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-05-01/{y}-08-31",
                          query={"eo:cloud_cover": {"lt": 5}}, max_items=300).items())
    by = collections.defaultdict(list)
    for i in its:
        if i.assets["swir16"].href.startswith("http"): by[i.properties.get("s2:mgrs_tile") or i.id.split("_")[1]].append(i)
    return by

def composite(bbox, its, shape, n=6):
    seen = set(); S = []; R = []; NR = []; RGB = []; used = []
    for it in sorted(its, key=lambda i: i.properties["eo:cloud_cover"]):
        d = it.datetime.date()
        if d in seen: continue
        try: s = rd(it.assets["swir16"].href, bbox, shape); r = rd(it.assets["red"].href, bbox, shape); nr = rd(it.assets["nir"].href, bbox, shape)
        except Exception as e: print("skip", it.id, str(e)[:60], flush=True); continue
        if (s > 0).mean() < 0.75: continue
        seen.add(d); ok = s > 0; S.append(np.where(ok, s, np.nan)); R.append(np.where(ok, r, np.nan)); NR.append(np.where(ok, nr, np.nan)); used.append(d.isoformat())
        if len(RGB) < 3:
            g, b = (rd(it.assets[k].href, bbox, shape) for k in ("green", "blue"))
            RGB.append(np.where(ok[..., None], np.dstack([r, g, b]), np.nan))
        if len(used) == n: break
    if len(used) < 3: return None
    rgb = (np.clip(np.nan_to_num(np.nanmedian(RGB, 0)) / 0.45, 0, 1) ** 0.9 * 255).astype("u1")
    red, nir = np.nanmedian(R, 0), np.nanmedian(NR, 0)
    with np.errstate(invalid="ignore", divide="ignore"): ndvi = (nir - red) / (nir + red)
    return dict(dates=sorted(used), swir=np.nanmedian(S, 0), red=red, ndvi=ndvi, rgb=rgb)

def clean(m, min_px=50):   # 50 px at 20 m = 2 ha
    lab, n = ndimage.label(m)
    if n == 0: return m
    s = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= min_px)[0])

def changed(a, b, t=0.2):
    with np.errstate(invalid="ignore", divide="ignore"):
        return (np.abs(a["red"] / b["red"] - 1) > t) | (np.abs(a["swir"] / b["swir"] - 1) > t)

def run(i):
    name, bbox = list(SITES.items())[i]
    by_year = {y: items(bbox, y) for y in YEARS}
    from shapely.geometry import shape as shp, box
    B = box(*bbox); score = {}
    for t in set().union(*[set(b) for b in by_year.values()]):
        cov = [max([shp(i.geometry).intersection(B).area / B.area for i in b.get(t, [])] or [0]) for b in by_year.values()]
        score[t] = (round(min(cov), 2), min(len(b.get(t, [])) for b in by_year.values()))
    print("tiles", score, flush=True)
    tile = max(score, key=score.get)
    full = rd(by_year[YEARS[-1]][tile][0].assets["swir16"].href, bbox).shape   # SWIR is native 20 m
    shape = full
    print(name, "tile", tile, "shape", shape, flush=True)
    C = {}
    for y in YEARS:
        c = composite(bbox, by_year[y].get(tile, []), shape)
        if c is None: print(name, y, "too few scenes", flush=True); continue
        C[y] = c; print(name, y, c["dates"], flush=True)
    ys = sorted(C); px = 0.04   # ha per 20 m pixel
    green = np.zeros(C[BASE]["red"].shape, bool); water = np.zeros_like(green)
    for y in ys:
        green |= np.nan_to_num(C[y]["ndvi"]) > 0.3
        rgb = C[y]["rgb"].astype(int); water |= (rgb[..., 2] >= rgb[..., 0]) & (rgb[..., 0] > 0)
    land = ~(green | water)
    dist = {y: clean(changed(C[y], C[BASE]) & land) for y in ys if y != BASE}
    act = {y: clean(changed(C[y], C[ys[k - 1]]) & land) for k, y in enumerate(ys) if k > 0}
    out = dict(site=name, bbox=bbox, tile=tile, base_year=BASE, pixel_m=20, years={})
    for y in ys:
        out["years"][y] = dict(dates=C[y]["dates"],
                               changed_since_base_km2=round(dist[y].sum() * px / 100, 2) if y in dist else None,
                               new_change_km2=round(act[y].sum() * px / 100, 2) if y in act else None,
                               green_km2=round(clean(np.nan_to_num(C[y]["ndvi"]) > 0.3).sum() * px / 100, 2))
    out["land_km2"] = round(land.sum() * px / 100, 1)
    slug = f"{dict(redsea='rsg', mines='mine', west='west', industry='ind').get(sys.argv[1], 'urban')}_{i + 1}"
    json.dump(out, open(f"{slug}.json", "w"), indent=1)
    np.savez_compressed(f"{slug}_maps.npz", land=land, **{f"rgb_{y}": C[y]["rgb"] for y in ys}, **{f"green_{y}": np.nan_to_num(C[y]["ndvi"]) > 0.3 for y in ys},
                        **{f"dist_{y}": dist[y] for y in dist}, **{f"act_{y}": act[y] for y in act})
    fig, ax = plt.subplots(1, 3, figsize=(16, 8))
    ax[0].imshow(C[BASE]["rgb"]); ax[0].set_title(f"{name}: {BASE}")
    ax[1].imshow(C[ys[-1]]["rgb"]); ax[1].set_title(f"{ys[-1]}")
    first = np.full(C[BASE]["red"].shape, np.nan)
    for y in reversed([y for y in ys if y in dist]): first[dist[y]] = y
    im = ax[2].imshow(first, cmap="viridis", vmin=2019, vmax=2026); plt.colorbar(im, ax=ax[2], shrink=0.5)
    ax[2].set_title("year first changed vs 2018")
    for a in ax: a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); fig.savefig(f"{slug}.png", dpi=80)
    print(json.dumps(out)[:3000])

if __name__ == "__main__":
    run(int(sys.argv[2]))
