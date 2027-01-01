"""Draw charts/plans.png from results/results.json: python src/make_chart.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
p = json.loads((ROOT / "results/results.json").read_text(encoding="utf8"))["plans"]
names = {"Follow demand": "Follow demand", "Maruti's real output": "Maruti's real output", "Mixed": "Cheapest mix",
         "Steady": "Steady output", "Mixed, redone monthly": "Cheapest mix,\nredone monthly"}
mon = "Apr May Jun Jul Aug Sep Oct Nov Dec Jan Feb Mar".split()
INK, BLUE, GREY = "#182733", "#1f55a8", "#93a5b4"
plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1, 1.25]}, facecolor="white")
base = p["Perfect forecast"]["total"]
v = [(p[k]["total"] - base) / 1e7 for k in names]
a.barh(list(names.values()), v, color=[BLUE if "redone" in k else GREY for k in names], height=.55)
for i, x in enumerate(v): a.text(x + 7, i, f"₹{x:.0f} crore", va="center")
a.set_xlim(0, max(v) * 1.25); a.set_xticks([])
a.set_title("Extra cost over the lowest possible", loc="left", weight="bold")
for k, c in (("Mixed", GREY), ("Mixed, redone monthly", BLUE)):
    s = [x / 1000 for x in p[k]["stock"]]
    b.plot(mon, s, color=c, lw=2.5)
b.axhline(0, color=INK, lw=1)
b.text(8.3, -62, "Planned once\nin March", color=INK, ha="right"); b.text(9.1, 24, "Redone every month", color=INK, ha="center")
b.set_ylabel("Thousand cars (below zero: owed)"); b.grid(axis="y", color="#dde3e7"); b.set_axisbelow(True)
b.set_title("Cars in stock at month end, FY2024-25", loc="left", weight="bold")
for x in (a, b): x.spines[["top", "right", "bottom"]].set_visible(False)
a.tick_params(length=0); b.tick_params(length=0)
fig.tight_layout(w_pad=3); (ROOT / "charts").mkdir(exist_ok=True)
fig.savefig(ROOT / "charts/plans.png", dpi=130)
