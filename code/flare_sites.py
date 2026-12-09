"""Turn Case Study 02 detections into a georeferenced flare-site table."""
import json, glob, re, ssl, fsspec, rasterio, numpy as np, pystac_client
from rasterio.warp import transform_bounds, transform as wtransform
from rasterio.windows import from_bounds
from scipy import ndimage
from flare_scan import SITES
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
fs = fsspec.filesystem("https", client_kwargs={"trust_env": True}, ssl=ctx, skip_instance_cache=True)
r = json.load(open("flares_full.json"))
rows = []
for site, bbox in SITES.items():
    rec = next(x for x in r if x["site"] == site and x.get("item"))
    cat = pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
    it = cat.get_collection("sentinel-2-l2a").get_item(rec["item"])
    with rasterio.open(it.assets["swir22"].href, opener=fs.open) as src:
        b = transform_bounds("EPSG:4326", src.crs, *bbox)
        w = from_bounds(*b, src.transform)
        T = src.window_transform(w); crs = src.crs
    files = sorted(glob.glob(f"flare_{site.replace(' ','_')}_20*.npz"))
    dates = [re.search(r"(\d{4}-\d{2}-\d{2})", f).group(1) for f in files]
    hots = [ndimage.binary_dilation(np.load(f)["hot"], iterations=1) for f in files]
    vals = [np.load(f)["b12"] > 0 for f in files]
    hot_n = sum(h.astype(int) for h in hots); val_n = sum(v.astype(int) for v in vals)
    freq = np.where(val_n > 0, hot_n / np.maximum(val_n, 1), 0)
    lab, n = ndimage.label(freq > 0, structure=np.ones((3, 3)))
    for k in range(1, n + 1):
        m = lab == k
        cy, cx = ndimage.center_of_mass(m)
        x, y = T * (cx + 0.5, cy + 0.5)
        lon, lat = wtransform(crs, "EPSG:4326", [x], [y])
        seen = [d for d, h in zip(dates, hots) if (h & m).any()]
        covered = [d for d, v in zip(dates, vals) if (v & m).any()]
        rows.append(dict(area=site, lat=round(lat[0], 5), lon=round(lon[0], 5),
                         scenes_detected=len(seen), scenes_clear=len(covered),
                         detection_share=round(len(seen) / max(len(covered), 1), 2),
                         first_seen=seen[0], last_seen=seen[-1],
                         persistent=len(seen) / max(len(covered), 1) >= 0.5))
rows.sort(key=lambda d: (d["area"], -d["detection_share"]))
for i, d in enumerate(rows, 1):
    d["site_id"] = f"TAYF-FL-{i:03d}"
json.dump(rows, open("flare_sites.json", "w"), indent=1)
print(len(rows), "sites;", sum(d["persistent"] for d in rows), "persistent")
for d in rows:
    if d["persistent"]: print(d)
