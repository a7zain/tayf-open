"""Case Study 02: gas flares in the Eastern Province from Sentinel-2 SWIR.
Hot pixel test (per 20 m pixel, L2A reflectance):
  B12 > 0.8, B11 > 0.6, B12 > 1.5 x B8A, and B12 at least 0.3 above its 9x9 median.
Surfaces rarely reflect above 0.6-0.8 in SWIR; a gas flame emits strongly at 1.6-2.2 um,
pushing both SWIR bands toward or above 1 while NIR stays lower. Bright roofs and glint
are bright in NIR too, so the B12 > 1.5 x B8A test removes them.
Each 8-connected cluster of hot pixels is counted as one active flare.
One least-cloudy scene per month per site, Jan 2025 - Nov 2026.
"""
import sys, json, numpy as np, pystac_client
from scipy import ndimage
from rio_range import read

SITES = {
    "Abqaiq": [49.60, 25.88, 49.74, 25.98],
    "Ras Tanura": [50.08, 26.58, 50.20, 26.72],
    "Jubail": [49.40, 26.90, 49.66, 27.12],
}
cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")

def months(start=(2025, 1), end=(2026, 11)):
    y, m = start
    while (y, m) <= end:
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1

def scan_one(site, bbox, y, m):
    if True:
        ny, nm = (y, m + 1) if m < 12 else (y + 1, 1)
        items = list(cat.search(collections=["sentinel-2-l2a"], bbox=bbox,
                                datetime=f"{y}-{m:02d}-01/{ny}-{nm:02d}-01",
                                query={"eo:cloud_cover": {"lt": 20}}).items())
        if not items:
            return dict(site=site, month=f"{y}-{m:02d}", date=None)
        it = min(items, key=lambda i: (i.properties.get("s2:nodata_pixel_percentage", 0) > 5, i.properties["eo:cloud_cover"]))
        b11 = read(it.assets["swir16"].href, bbox)[0].astype("f4") / 10000
        b12 = read(it.assets["swir22"].href, bbox, out_shape=b11.shape)[0].astype("f4") / 10000
        b8a = read(it.assets["nir08"].href, bbox, out_shape=b11.shape)[0].astype("f4") / 10000
        valid = (b11 > 0) & (b12 > 0) & (b8a > 0)
        bg = ndimage.median_filter(b12, size=9)
        hot = valid & (b12 > 0.8) & (b11 > 0.6) & (b12 > 1.5 * b8a) & (b12 - bg > 0.3)
        lab, ncl = ndimage.label(hot, structure=np.ones((3, 3)))
        rec = dict(site=site, month=f"{y}-{m:02d}", date=it.datetime.date().isoformat(),
                   item=it.id, cloud=round(it.properties["eo:cloud_cover"], 1),
                   hot=int(hot.sum()), clusters=int(ncl), valid=round(float(valid.mean()),2), b12max=round(float(b12[valid].max()), 3))
        print(json.dumps(rec), flush=True)
        if rec["hot"]:
            np.savez_compressed(f"flare_{site.replace(' ','_')}_{rec['date']}.npz", b8a=b8a, b11=b11, b12=b12, hot=hot)
        return rec

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test"
    mlist = [(2026, 5)] if mode == "test" else list(months())
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(s, b, y, m) for s, b in SITES.items() for y, m in mlist]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda j: scan_one(*j), jobs))
    json.dump(res, open(f"flares_{mode}.json", "w"), indent=1)
