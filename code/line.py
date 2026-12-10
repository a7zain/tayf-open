"""Case Study 08 (first pass): ground disturbance along NEOM's The Line corridor from Sentinel-2 L2A, 2019-2026.
Author: Ahmed Zainaddin (Tayf).
A first pass over 34.80-36.30 E, 27.80-28.40 N found the earthworks along a straight line, lat = 31.0825 - 0.0845 * lon
(28.14 N at 34.8 E to 28.03 N at 36.1 E). This pass follows that line from 34.45 E to 36.55 E in seven boxes 0.3 deg wide
and 0.09 deg tall, one per runner, and counts change inside a band 2 km either side of the line. Base-year water
(SWIR-1 below 0.05) is left out. Per box and year:
median of up to six clearest summer scenes (May-August, cloud < 5%, image covering >= 75% of the box),
read at 20 m. Summer only, so sun angle and mountain shadows are alike from year to year.
Disturbed in year y: red (B04) or SWIR-1 (B11) differs by more than 20% from the 2020 base (before earthworks
began in October 2021). Active in year y: the same test against year y-1. Patches under 2 ha are dropped.
Usage: python line.py site <i>"""
import sys, json, time, collections, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

LAT = lambda lon: 31.0825 - 0.0845 * lon
SITES = {f"Line segment {k + 1}": [round(34.45 + 0.3 * k, 2), round(LAT(34.6 + 0.3 * k) - 0.045, 3),
                                   round(34.75 + 0.3 * k, 2), round(LAT(34.6 + 0.3 * k) + 0.045, 3)] for k in range(7)}
BAND = 0.018   # degrees of latitude, about 2 km
YEARS = list(range(2019, 2027)); BASE = 2020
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
    seen = set(); S = []; R = []; RGB = []; used = []
    for it in sorted(its, key=lambda i: i.properties["eo:cloud_cover"]):
        d = it.datetime.date()
        if d in seen: continue
        try: s = rd(it.assets["swir16"].href, bbox, shape); r = rd(it.assets["red"].href, bbox, shape)
        except Exception as e: print("skip", it.id, str(e)[:60], flush=True); continue
        if (s > 0).mean() < 0.75: continue
        seen.add(d); ok = s > 0; S.append(np.where(ok, s, np.nan)); R.append(np.where(ok, r, np.nan)); used.append(d.isoformat())
        if len(RGB) < 3:
            g, b = (rd(it.assets[k].href, bbox, shape) for k in ("green", "blue"))
            RGB.append(np.where(ok[..., None], np.dstack([r, g, b]), np.nan))
        if len(used) == n: break
    if len(used) < 3: return None
    rgb = (np.clip(np.nan_to_num(np.nanmedian(RGB, 0)) / 0.45, 0, 1) ** 0.9 * 255).astype("u1")
    return dict(dates=sorted(used), swir=np.nanmedian(S, 0), red=np.nanmedian(R, 0), rgb=rgb)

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
    H, W = C[BASE]["red"].shape
    lon = bbox[0] + (bbox[2] - bbox[0]) * (np.arange(W) + 0.5) / W; lat = bbox[3] - (bbox[3] - bbox[1]) * (np.arange(H) + 0.5) / H
    band = np.abs(lat[:, None] - LAT(lon)[None, :]) < BAND
    land = ~(np.nan_to_num(C[BASE]["swir"], nan=1) < 0.05)
    dist = {y: clean(changed(C[y], C[BASE]) & land) for y in ys if y != BASE}
    act = {y: clean(changed(C[y], C[ys[k - 1]]) & land) for k, y in enumerate(ys) if k > 0}
    out = dict(site=name, bbox=bbox, tile=tile, base_year=BASE, pixel_m=20, years={})
    for y in ys:
        out["years"][y] = dict(dates=C[y]["dates"],
                               band_disturbed_km2=round((dist[y] & band).sum() * px / 100, 2) if y in dist else None,
                               band_active_km2=round((act[y] & band).sum() * px / 100, 2) if y in act else None,
                               box_disturbed_km2=round(dist[y].sum() * px / 100, 2) if y in dist else None)
    out["band_km2"] = round((band & land).sum() * px / 100, 2)
    slug = f"line_{i + 1}"
    json.dump(out, open(f"{slug}.json", "w"), indent=1)
    np.savez_compressed(f"{slug}_maps.npz", band=band, land=land, **{f"rgb_{y}": C[y]["rgb"] for y in ys},
                        **{f"dist_{y}": dist[y] for y in dist}, **{f"act_{y}": act[y] for y in act})
    fig, ax = plt.subplots(3, 1, figsize=(14, 8))
    ax[0].imshow(C[BASE]["rgb"]); ax[0].set_title(f"{name}: {BASE}")
    ax[1].imshow(C[ys[-1]]["rgb"]); ax[1].set_title(f"{ys[-1]}")
    first = np.full(C[BASE]["red"].shape, np.nan)
    for y in reversed([y for y in ys if y in dist]): first[dist[y]] = y
    im = ax[2].imshow(first, cmap="viridis", vmin=2019, vmax=2026); plt.colorbar(im, ax=ax[2], shrink=0.5)
    ax[2].set_title("year first disturbed vs 2020")
    for a in ax: a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); fig.savefig(f"{slug}.png", dpi=80)
    print(json.dumps(out)[:3000])

if __name__ == "__main__":
    run(int(sys.argv[2]))
