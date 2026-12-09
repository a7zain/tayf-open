"""Persistence and monthly counts for Case Study 02."""
import json, glob, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy import ndimage
r = json.load(open("flares_full.json"))
SITES = ["Abqaiq", "Ras Tanura", "Jubail"]
summary = {}
fig, ax = plt.subplots(1, 3, figsize=(18, 7), facecolor="#0A0F1C")
for a, s in zip(ax, SITES):
    fs = sorted(glob.glob(f"flare_{s.replace(' ','_')}_20*.npz"))
    hot_n = None; val_n = None; best = None
    for f in fs:
        d = np.load(f)
        valid = d["b12"] > 0
        hot = ndimage.binary_dilation(d["hot"], iterations=1)
        hot_n = hot.astype(int) if hot_n is None else hot_n + hot
        val_n = valid.astype(int) if val_n is None else val_n + valid
        if best is None or valid.mean() > best[1]:
            best = (d["b12"], valid.mean())
    freq = np.where(val_n > 0, hot_n / np.maximum(val_n, 1), 0)
    lab, n = ndimage.label(freq > 0, structure=np.ones((3, 3)))
    peak = ndimage.maximum(freq, lab, range(1, n + 1)) if n else np.array([])
    cy, cx = (np.array(ndimage.center_of_mass(freq > 0, lab, range(1, n + 1))).T if n else ([], []))
    persistent = int((peak >= 0.5).sum()); seen = int(n)
    summary[s] = dict(sites_ever=seen, persistent_50=persistent, scenes=len(fs))
    a.imshow(np.clip(best[0], 0, 0.6), cmap="gray")
    sc = a.scatter(cx, cy, c=peak, cmap="inferno", vmin=0, vmax=1, s=30 + 120 * peak, edgecolors="white", linewidths=0.5)
    a.set_title(f"{s}: {persistent} persistent / {seen} ever detected", color="#EDE6D6", fontsize=14)
    a.axis("off")
cb = fig.colorbar(sc, ax=ax, fraction=0.02, pad=0.01); cb.set_label("Share of clear scenes with a detection", color="#EDE6D6")
cb.ax.yaxis.set_tick_params(color="#EDE6D6"); plt.setp(cb.ax.get_yticklabels(), color="#EDE6D6")
plt.savefig("fig/cs02_map.png", dpi=110, bbox_inches="tight", facecolor="#0A0F1C")
# monthly counts, full-coverage scenes only
series = {}
for s in SITES:
    rows = [x for x in r if x["site"] == s and x.get("date")]
    mx = max(x["valid"] for x in rows)
    series[s] = [(x["month"], x["clusters"] if x["valid"] >= mx - 0.05 else None) for x in rows]
json.dump(dict(summary=summary, series=series), open("cs02_results.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
for s in SITES: print(s, [c for _, c in series[s]])
