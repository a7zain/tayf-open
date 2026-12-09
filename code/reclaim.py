"""Case Study 05 (first pass): land built out into the sea at Saudi coastal mega-projects, Sentinel-2 L2A.
Author: Ahmed Zainaddin (Tayf).
Per site and year (2018-2026): up to six clearest dates of the year (cloud < 10%, one scene per date,
one MGRS tile per site), per-pixel water fraction from NDWI = (green - NIR)/(green + NIR) > 0.
Water = wet in at least half of the scenes that saw the pixel. Compared with the first year:
  land_from_sea = water in the base year, land now (reclamation, causeways, piers)
  sea_from_land = land in the base year, water now (dredged basins, marinas, channels, or erosion)
Patches under 0.5 ha are dropped. Only pixels seen in every year are counted.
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
}
YEARS = list(range(2018, 2027))
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def items(bbox, y):
    its = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-01-01/{y}-12-31",
                          query={"eo:cloud_cover": {"lt": 10}}, max_items=400).items())
    by = collections.defaultdict(list)
    for i in its: by[i.properties.get("s2:mgrs_tile") or i.id.split("_")[1]].append(i)
    return by

def choose_tile(bbox, by_year):
    from shapely.geometry import shape, box
    B = box(*bbox); score = {}
    for t in set().union(*[set(b) for b in by_year.values()]):
        its = [i for b in by_year.values() for i in b.get(t, [])]
        cov = max(shape(i.geometry).intersection(B).area / B.area for i in its)
        score[t] = (round(cov, 2), min(len(b.get(t, [])) for b in by_year.values()))
    print("tiles", score, flush=True)
    return max(score, key=score.get)

def composite(bbox, its, n=6):
    seen = set(); pick = []
    for i in sorted(its, key=lambda i: i.properties["eo:cloud_cover"]):
        d = i.datetime.date()
        if d not in seen: seen.add(d); pick.append(i)
    pick = pick[:n]; shape = None; W = V = None; rgb = None
    for k, it in enumerate(pick):
        g = read(it.assets["green"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4; shape = g.shape
        nn = read(it.assets["nir"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
        ok = (g > 0) & (nn > 0); wet = ok & ((g - nn) / (g + nn + 1e-6) > 0)
        W = wet.astype("u1") if W is None else W + wet; V = ok.astype("u1") if V is None else V + ok
        if k == 0:
            r = read(it.assets["red"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
            b = read(it.assets["blue"].href, bbox, out_shape=shape)[0].astype("f4") * 1e-4
            rgb = (np.clip(np.dstack([r, g, b]) / 0.3, 0, 1) ** 0.8 * 255).astype("u1")[::2, ::2]
    return dict(dates=sorted(i.datetime.date().isoformat() for i in pick), water=(W >= np.maximum(V, 1) / 2) & (V > 0), valid=V, rgb=rgb)

def clean(m, min_px=50):
    lab, n = ndimage.label(m)
    if n == 0: return m
    s = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= min_px)[0])

def run(i):
    name, bbox = list(SITES.items())[i]
    by_year = {y: items(bbox, y) for y in YEARS}
    tile = choose_tile(bbox, by_year)
    C = {}
    for y in YEARS:
        its = by_year[y].get(tile, [])
        if len(its) < 3: print(name, y, "too few scenes", len(its), flush=True); continue
        C[y] = composite(bbox, its); print(name, y, C[y]["dates"], flush=True)
    ys = sorted(C); y0 = ys[0]
    seen_all = np.logical_and.reduce([C[y]["valid"] >= 2 for y in ys])
    base = C[y0]["water"] & seen_all
    out = dict(site=name, bbox=bbox, tile=tile, base_year=y0, years={})
    for y in ys:
        w = C[y]["water"] & seen_all
        lfs = clean(base & ~w & seen_all); sfl = clean(~base & w & seen_all)
        out["years"][y] = dict(dates=C[y]["dates"], water_km2=round(w.sum() / 1e4, 3),
                               land_from_sea_km2=round(lfs.sum() / 1e4, 3), sea_from_land_km2=round(sfl.sum() / 1e4, 3))
        if y == ys[-1]: L, S = lfs, sfl
    slug = name.split(",")[0].replace(" ", "_")
    json.dump(out, open(f"rc_{slug}.json", "w"), indent=1)
    np.savez_compressed(f"rc_{slug}_maps.npz", base=base, last=C[ys[-1]]["water"] & seen_all, land_from_sea=L, sea_from_land=S,
                        rgb_first=C[y0]["rgb"], rgb_last=C[ys[-1]]["rgb"])
    fig, ax = plt.subplots(1, 3, figsize=(18, 6.5))
    ax[0].imshow(C[y0]["rgb"]); ax[0].set_title(f"{name}: {C[y0]['dates'][0][:4]} (true colour)")
    ax[1].imshow(C[ys[-1]]["rgb"]); ax[1].set_title(f"{ys[-1]} (true colour)")
    m = np.zeros(base.shape + (3,)); m[:] = 0.93; m[base] = (0.75, 0.84, 0.9); m[L] = (0.85, 0.45, 0.1); m[S] = (0.1, 0.35, 0.8)
    ax[2].imshow(m); ax[2].set_title(f"orange: sea turned land ({out['years'][ys[-1]]['land_from_sea_km2']} km²), blue: land turned sea")
    for a in ax: a.set_xticks([]); a.set_yticks([])
    fig.tight_layout(); fig.savefig(f"rc_{slug}.png", dpi=90)
    print(json.dumps(out)[:2000])

if __name__ == "__main__":
    run(int(sys.argv[2]))
