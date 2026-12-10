"""Case Study 05 (first pass): land built out into the sea at Saudi coastal mega-projects, Sentinel-2 L2A.
Author: Ahmed Zainaddin (Tayf).
Per site and year (2017-2026): up to six clearest dates of the year (cloud < 10%, one scene per date,
one MGRS tile per site), per-pixel water fraction from NDWI = (green - NIR)/(green + NIR) > 0.
Water = wet in at least half of the scenes that saw the pixel. Base = the first two years:
  land_from_sea = sea (water in both base years, part of a water body >= 2 km2) that is land now
  sea_from_land = land in both base years that is water now (dredged basins, marinas, channels, erosion)
Only changes within 1 km of the base sea and seen in every year count; patches under 0.5 ha are dropped.
The headline change needs the new state in both of the last two years, so one tide cannot make it.
Usage: python reclaim.py site <i>"""
import sys, json, collections, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

SITES = {  # lon_min, lat_min, lon_max, lat_max
    "Shura Island, Red Sea Global": [36.84, 25.40, 37.06, 25.60],
    "Port of NEOM, Duba":           [35.42, 27.45, 35.66, 27.68],
    "Jeddah waterfront":            [39.05, 21.45, 39.20, 21.68],
    "Ras Al-Khair":                 [49.10, 27.42, 49.32, 27.60],
    "Dammam and Al Khobar waterfront": [50.05, 26.28, 50.25, 26.48],
    "Jubail Industrial City coast":   [49.55, 26.90, 49.78, 27.06],
}
YEARS = list(range(2017, 2027))
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def items(bbox, y):
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-01-01/{y}-12-31",
                          query={"eo:cloud_cover": {"lt": 10}}, max_items=400).items())
    by = collections.defaultdict(list)
    for i in its: by[i.properties.get("s2:mgrs_tile") or i.id.split("_")[1]].append(i)
    return by

def choose_tile(bbox, by_year):
    """The tile that covers most of the box in its WORST year (so the base year is not empty), then most scenes."""
    from shapely.geometry import shape, box
    B = box(*bbox); score = {}
    for t in set().union(*[set(b) for b in by_year.values()]):
        cov = [max([shape(i.geometry).intersection(B).area / B.area for i in b.get(t, [])] or [0]) for b in by_year.values()]
        score[t] = (round(min(cov), 2), min(len(b.get(t, [])) for b in by_year.values()))
    print("tiles", score, flush=True)
    return max(score, key=score.get)

def composite(bbox, its, n=6, min_cover=0.9):
    """Median water state of up to n clear scenes that actually cover the box (older items can carry
    a whole-tile footprint over a partly empty image, so coverage is checked on the pixels)."""
    seen = set(); shape = None; W = V = None; rgb = None; used = []
    for it in sorted(its, key=lambda i: i.properties["eo:cloud_cover"]):
        d = it.datetime.date()
        if d in seen or not it.assets["green"].href.startswith("http"): continue   # skip requester-pays JP2 items
        try: g = read(it.assets["green"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        except Exception as e: print("skip", it.id, str(e)[:80], flush=True); continue
        if shape is None and (g > 0).mean() < min_cover: continue   # first scene fixes the grid: must be full
        shape = g.shape
        if (g > 0).mean() < min_cover: continue
        seen.add(d)
        try: nn = read(it.assets["nir"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        except Exception as e: print("skip", it.id, str(e)[:80], flush=True); continue
        ok = (g > 0) & (nn > 0); wet = ok & ((g - nn) / (g + nn + 1e-6) > 0)
        W = wet.astype("u1") if W is None else W + wet; V = ok.astype("u1") if V is None else V + ok
        if rgb is None:
            r = read(it.assets["red"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
            b = read(it.assets["blue"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
            rgb = (np.clip(np.dstack([r, g, b]) / 0.3, 0, 1) ** 0.8 * 255).astype("u1")[::2, ::2]
        used.append(d.isoformat())
        if len(used) == n: break
    if len(used) < 3: return None
    return dict(dates=sorted(used), water=(W >= np.maximum(V, 1) / 2) & (V > 0), valid=V, rgb=rgb)

def clean(m, min_px=50):
    lab, n = ndimage.label(m)
    if n == 0: return m
    s = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= min_px)[0])

def sea_of(w):
    lab, n = ndimage.label(w)
    if n == 0: return w
    s = ndimage.sum(w, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= 20000)[0])     # water bodies of at least 2 km2

def run(i):
    name, bbox = list(SITES.items())[i]
    by_year = {y: items(bbox, y) for y in YEARS}
    tile = choose_tile(bbox, by_year)
    C = {}
    for y in YEARS:
        its = by_year[y].get(tile, [])
        if len(its) < 3: print(name, y, "too few scenes", len(its), flush=True); continue
        c = composite(bbox, its)
        if c is None: print(name, y, "too few full-cover scenes", flush=True); continue
        C[y] = c; print(name, y, c["dates"], flush=True)
    ys = sorted(C)
    seen_all = np.logical_and.reduce([C[y]["valid"] >= 2 for y in ys])
    W = {y: C[y]["water"] & seen_all for y in ys}
    # stable base: water in both of the first two years; coast = within 1 km of that sea
    base = sea_of(W[ys[0]] & W[ys[1]])
    land0 = ~(W[ys[0]] | W[ys[1]]) & seen_all
    coast = ndimage.binary_dilation(base, iterations=100) & seen_all
    out = dict(site=name, bbox=bbox, tile=tile, base_years=ys[:2], years={})
    for y in ys:
        lfs = clean(base & ~W[y] & coast); sfl = clean(land0 & W[y] & coast)
        out["years"][y] = dict(dates=C[y]["dates"], land_from_sea_km2=round(lfs.sum() / 1e4, 3), sea_from_land_km2=round(sfl.sum() / 1e4, 3))
    # headline: land in BOTH of the last two years (or water in both), so one tide cannot make it
    e1, e2 = ys[-2], ys[-1]
    L = clean(base & ~W[e1] & ~W[e2] & coast); S = clean(land0 & W[e1] & W[e2] & coast)
    out["change_km2"] = dict(land_from_sea=round(L.sum() / 1e4, 3), sea_from_land=round(S.sum() / 1e4, 3),
                             period=f"{ys[0]}-{str(ys[1])[2:]} vs {e1}-{str(e2)[2:]}")
    slug = name.split(",")[0].replace(" ", "_")
    json.dump(out, open(f"rc_{slug}.json", "w"), indent=1)
    np.savez_compressed(f"rc_{slug}_maps.npz", base=base, land_from_sea=L, sea_from_land=S, seen=seen_all,
                        rgb_first=C[ys[0]]["rgb"], rgb_last=C[e2]["rgb"])
    fig, ax = plt.subplots(1, 3, figsize=(18, 6.5))
    ax[0].imshow(C[ys[0]]["rgb"]); ax[0].set_title(f"{name}: {ys[0]} (true colour)")
    ax[1].imshow(C[e2]["rgb"]); ax[1].set_title(f"{e2} (true colour)")
    m = np.zeros(base.shape + (3,)); m[:] = 0.93; m[base] = (0.75, 0.84, 0.9); m[~seen_all] = 1; m[L] = (0.85, 0.45, 0.1); m[S] = (0.1, 0.35, 0.8)
    ax[2].imshow(m); ax[2].set_title(f"orange: sea to land {out['change_km2']['land_from_sea']} km², blue: land to sea {out['change_km2']['sea_from_land']} km²")
    for a in ax: a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); fig.savefig(f"rc_{slug}.png", dpi=90)
    print(json.dumps(out)[:2500])

if __name__ == "__main__":
    run(int(sys.argv[2]))
