"""Monthly flare monitor for the Eastern Province (extends Case Study 02 month by month).

For one calendar month (default: the previous month), take the least-cloudy Sentinel-2 L2A
scene per area, apply the Case Study 02 hot-pixel test, and match each hot cluster to the
published flare sites (data/flare-sites-eastern-province-2025-2026.csv) within 100 m.
Writes/replaces that month's rows in:
  data/flare-monitor-monthly.csv  one row per area: scene, hot clusters, persistent sites lit, new spots
  data/flare-monitor-sites.csv    one row per published site: lit or not that month (blank if not covered)
Usage: python flare_monitor.py [YYYY-MM]
"""
import sys, csv, json, math, datetime as dt, numpy as np, pystac_client, rasterio
from rasterio.warp import transform_bounds, transform as wtransform
from rasterio.windows import from_bounds
from scipy import ndimage
from flare_scan import SITES

DATA = "../data"
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def read_win(href, bbox, out_shape=None):
    # GDAL's own HTTP reader (no fsspec opener): this runs on GitHub's machines, which reach the bucket directly
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), rasterio.open(href) as src:
        b = transform_bounds("EPSG:4326", src.crs, *bbox); w = from_bounds(*b, src.transform)
        kw = dict(window=w, boundless=True, fill_value=0)
        if out_shape: kw["out_shape"] = out_shape
        a = src.read(1, **kw); T = src.window_transform(w); crs = src.crs
        if out_shape: T = T * T.scale(w.width / out_shape[1], w.height / out_shape[0])
        return a, T, crs

def dist_m(lat1, lon1, lat2, lon2):
    return math.hypot((lat1 - lat2) * 111320, (lon1 - lon2) * 111320 * math.cos(math.radians(lat1)))

def scan(area, bbox, y, m, sites):
    ny, nm = (y, m + 1) if m < 12 else (y + 1, 1)
    items = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox, datetime=f"{y}-{m:02d}-01/{ny}-{nm:02d}-01",
                            query={"eo:cloud_cover": {"lt": 20}}).items())
    if not items: return None, {}
    it = min(items, key=lambda i: (i.properties.get("s2:nodata_pixel_percentage", 0) > 5, i.properties["eo:cloud_cover"]))
    b11, T, crs = read_win(it.assets["swir16"].href, bbox)
    b12 = read_win(it.assets["swir22"].href, bbox, b11.shape)[0]
    b8a = read_win(it.assets["nir08"].href, bbox, b11.shape)[0]
    b11, b12, b8a = (x.astype("f4") / 10000 for x in (b11, b12, b8a))
    valid = (b11 > 0) & (b12 > 0) & (b8a > 0)
    bg = ndimage.median_filter(b12, size=9)
    hot = valid & (b12 > 0.8) & (b11 > 0.6) & (b12 > 1.5 * b8a) & (b12 - bg > 0.3)
    lab, n = ndimage.label(hot, structure=np.ones((3, 3)))
    spots = []
    for k in range(1, n + 1):
        cy, cx = ndimage.center_of_mass(lab == k); x, yy = T * (cx + 0.5, cy + 0.5)
        lon, lat = wtransform(crs, "EPSG:4326", [x], [yy]); spots.append((lat[0], lon[0]))
    Tinv = ~T; status = {}
    for s in sites:
        if s["area"] != area: continue
        xs, ys = wtransform("EPSG:4326", crs, [float(s["lon"])], [float(s["lat"])])
        c, r = Tinv * (xs[0], ys[0]); r, c = int(r), int(c)
        covered = 0 <= r < valid.shape[0] and 0 <= c < valid.shape[1] and valid[max(r-2,0):r+3, max(c-2,0):c+3].any()
        lit = any(dist_m(la, lo, float(s["lat"]), float(s["lon"])) <= 100 for la, lo in spots)
        status[s["site_id"]] = (bool(covered), bool(lit))
    matched = sum(1 for la, lo in spots if any(s["area"] == area and dist_m(la, lo, float(s["lat"]), float(s["lon"])) <= 100 for s in sites))
    pers = [s["site_id"] for s in sites if s["area"] == area and s["persistent"] == "True"]
    row = dict(month=f"{y}-{m:02d}", area=area, scene_date=it.datetime.date().isoformat(), sentinel2_item=it.id,
               cloud_pct=round(it.properties["eo:cloud_cover"], 1), area_covered_share=round(float(valid.mean()), 2),
               hot_spots=int(n), persistent_sites_lit=int(sum(bool(status[p][1]) for p in pers)),
               persistent_sites_covered=int(sum(bool(status[p][0]) for p in pers)), new_hot_spots=int(n - matched),
               new_hot_spot_coords=";".join(f"{la:.5f},{lo:.5f}" for la, lo in spots
                                          if not any(s["area"] == area and dist_m(la, lo, float(s["lat"]), float(s["lon"])) <= 100 for s in sites)))
    print(json.dumps(row), flush=True)
    return row, status

def replace_month(path, fields, month, rows):
    try: old = [r for r in csv.DictReader(open(path)) if r["month"] != month]
    except FileNotFoundError: old = []
    allr = sorted(old + rows, key=lambda r: (r["month"], r.get("area", ""), r.get("site_id", "")))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(allr)

if __name__ == "__main__":
    if len(sys.argv) > 1: y, m = map(int, sys.argv[1].split("-"))
    else:
        t = dt.date.today().replace(day=1) - dt.timedelta(days=1); y, m = t.year, t.month
    sites = list(csv.DictReader(open(f"{DATA}/flare-sites-eastern-province-2025-2026.csv")))
    rows, srows = [], []
    for area, bbox in SITES.items():
        row, st = scan(area, bbox, y, m, sites)
        if row is None: continue
        rows.append(row)
        for s in sites:
            if s["area"] == area:
                cov, lit = st[s["site_id"]]
                srows.append(dict(month=row["month"], site_id=s["site_id"], area=area, persistent=s["persistent"],
                                  scene_date=row["scene_date"], lit=(str(lit) if cov else "")))
    month = f"{y}-{m:02d}"
    replace_month(f"{DATA}/flare-monitor-monthly.csv", list(rows[0].keys()) if rows else ["month"], month, rows)
    replace_month(f"{DATA}/flare-monitor-sites.csv", ["month", "site_id", "area", "persistent", "scene_date", "lit"], month, srows)
    print("done", month, len(rows), "areas")
