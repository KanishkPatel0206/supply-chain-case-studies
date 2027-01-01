"""Build index.html and charts/yards.png from results: python src/build_page.py (after run.py)"""
import csv
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import network as n

ROOT = n.DATA.parent
r = json.loads((ROOT / "results/results.json").read_text(encoding="utf8")); C = r["cases"]
dots = [[float(d["lat"]), float(d["lon"])] for d in csv.DictReader(open(n.DATA / "map_dots.csv", encoding="utf8"))]
key = lambda c: f"{c['yards']}|{c['site'] or ''}|{c['exported']:g}"
data = {"towns": [[t["town"].replace("Nowrangapur", "Nabarangpur").replace("Kanayannur", "Kochi"), float(t["lat"]), float(t["lon"]), round(float(s), 5)] for t, s in zip(n.TOWNS, n.SHARE)], "dots": dots,
        "places": n.PLACE, "domestic": n.DOMESTIC,
        "cases": {key(c): {"c": round(c["crore"], 1), "p": round(c["per_car"]), "k": round(c["last_km"]), "a": c["at"], "s": [c["at"].index(x) for x in c["serves"]],
                           "f": c["flow"], "x": c["port"]} for c in C if c["trunk"] == n.TRUNK}}
html = (ROOT / "page/template.html").read_text(encoding="utf8").replace("__DATA__", json.dumps(data, separators=(",", ":")))
(ROOT / "index.html").write_text(html, encoding="utf8", newline="\n")

INK, BLUE, RUST, YELLOW = "#1b2a33", "#2457a6", "#b5481f", "#f2b61a"
plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
get = lambda k, s=None, e=0.0: next(c for c in C if (c["yards"], c["site"], c["exported"], c["trunk"]) == (k, s, e, n.TRUNK))
fig, (m, a) = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1, 1.05]}, facecolor="white")
q = np.array(dots); m.scatter(q[:, 1], q[:, 0], s=1.6, color="#a9b4bb", lw=0)
c = get(17)
for i, j in enumerate(c["serves"]): m.plot([n.XY[i, 1], n.XY[j, 1]], [n.XY[i, 0], n.XY[j, 0]], color="#6d7b84", lw=.6)
m.scatter(n.XY[c["at"], 1], n.XY[c["at"], 0], s=85, marker="s", color=YELLOW, edgecolor=INK, zorder=3, label="Stockyard")
for p, col in (("Haryana", BLUE), ("Gujarat", RUST)): m.scatter(*n.PLACE[p][::-1], s=130, marker="^", color=col, edgecolor="white", zorder=4, label=f"{p} plants" if p == "Haryana" else "Gujarat plant")
m.set_aspect(1 / np.cos(np.radians(23))); m.axis("off"); m.legend(frameon=False, loc="lower right"); m.set_title("Cheapest places for 17 stockyards", loc="left", weight="bold")
x = range(1, 26); a.plot(x, [get(k)["crore"] / 1000 for k in x], "-o", color=INK, lw=2.4, ms=5)
a.annotate("17 yards", (17, get(17)["crore"] / 1000), (17, 5.9), ha="center", arrowprops=dict(arrowstyle="-", color=INK))
a.set_ylim(0); a.set_xlabel("Number of stockyards"); a.set_ylabel("Delivery cost, ₹ thousand crore a year"); a.grid(axis="y", color="#e0e5e8"); a.spines[["top", "right"]].set_visible(False)
a.set_title("Savings fade as yards are added", loc="left", weight="bold")
fig.tight_layout(); (ROOT / "charts").mkdir(exist_ok=True); fig.savefig(ROOT / "charts/yards.png", dpi=130)
w = n.SHARE; print("centre of gravity", (n.XY * w[:, None]).sum(axis=0).round(2), len(html) // 1024, "KB")
