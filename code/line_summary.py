"""Case Study 08: summarise the line-years results (line_<k>.json and line_<k>_maps.npz, k = 1..7).
Author: Ahmed Zainaddin (Tayf).
line.py leaves out base-year water by SWIR-1 alone, which misses sun glint on the Gulf of Aqaba. Here water is
any pixel that is bluer than it is red in any summer image, grown by 3 pixels (60 m). Changed ground is then
counted inside the 2 km band, without water, in patches of at least 2 ha.
Writes data/the-line-earthworks-2019-2026.csv and data/the-line-segments.csv.
Usage: python line_summary.py <results dir> <repo root>"""
import sys, os, json, csv, numpy as np
from scipy import ndimage

def clean(m, min_px=50):
    lab, n = ndimage.label(m)
    if n == 0: return m
    s = ndimage.sum(m, lab, range(1, n + 1))
    return np.isin(lab, 1 + np.where(s >= min_px)[0])

def main(res, root):
    rows, segs = [], []
    for k in range(1, 8):
        z = np.load(os.path.join(res, f"line_{k}_maps.npz")); d = json.load(open(os.path.join(res, f"line_{k}.json")))
        ys = sorted(d["years"]); band = z["band"]; water = np.zeros(band.shape, bool)
        for y in ys:
            rgb = z[f"rgb_{y}"].astype(int); water |= (rgb[..., 2] >= rgb[..., 0]) & (rgb[..., 0] > 0)
        water = ndimage.binary_dilation(water, iterations=3); keep = band & ~water
        segs.append([d["site"], *d["bbox"], d["tile"], round(keep.sum() * 0.0004, 1)])
        for y in ys:
            D = round(clean(z[f"dist_{y}"] & keep).sum() * 0.0004, 2) if f"dist_{y}" in z else ""
            A = round(clean(z[f"act_{y}"] & keep).sum() * 0.0004, 2) if f"act_{y}" in z else ""
            rows.append([y, d["site"], d["tile"], D, A, ";".join(d["years"][y]["dates"])])
    with open(os.path.join(root, "data/the-line-earthworks-2019-2026.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["summer", "segment", "tile", "changed_since_2020_km2", "changed_since_previous_summer_km2", "scene_dates"]); w.writerows(rows)
    with open(os.path.join(root, "data/the-line-segments.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["segment", "lon_min", "lat_min", "lon_max", "lat_max", "tile", "band_land_km2"]); w.writerows(segs)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
