"""Rebuild results, page and chart: python src/run.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shortage as s

ROOT = Path(__file__).resolve().parents[1]
total = sum(s.LOSS)
cases = {"No defence": (0, 0), "2 weeks of spare chips": (2, 0), "4 weeks of spare chips": (4, 0), "8 weeks of spare chips": (8, 0),
         "Second supplier for 30%": (0, .3), "4 weeks and second supplier for 30%": (4, .3)}
res = {"total_lost": total, "cars_per_week": s.WEEK, "weeks_to_cover_everything": total / s.WEEK,
       "weeks_to_cover_aug_sep_2021": sum(s.LOSS[:2]) / s.WEEK, "weeks_to_cover_fy2021-22": sum(s.LOSS[:8]) / s.WEEK,
       "lowest_month": min(zip([s.MADE[m] for m in s.MONTHS], s.MONTHS)),
       "check_june_july_pace": 4 * (s.MADE["2021-06"] + s.MADE["2021-07"]) - sum(s.MADE[m] for m in s.MONTHS[:8]),
       "by_month": dict(zip(s.MONTHS, map(round, s.LOSS))),
       "cases": {k: {x: v for x, v in s.simulate(*c).items() if x != "rows"} for k, c in cases.items()}}
(ROOT / "results").mkdir(exist_ok=True); (ROOT / "charts").mkdir(exist_ok=True)
(ROOT / "results/results.json").write_text(json.dumps(res, indent=1), encoding="utf8")
data = {"months": s.MONTHS, "made": [s.MADE[m] for m in s.MONTHS], "loss": s.LOSS, "week": s.WEEK, "normal": s.NORMAL_END}
html = (ROOT / "page/template.html").read_text(encoding="utf8").replace("__DATA__", json.dumps(data))
(ROOT / "index.html").write_text(html, encoding="utf8", newline="\n")

INK = "#13281f"
plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
r = s.simulate(4)["rows"]; x = range(len(r)); k = 1000
fig, a = plt.subplots(figsize=(12, 5), facecolor="white")
a.bar(x, [q["made"] / k for q in r], color="#1d6b55", width=.72, label="Built")
b = [q["made"] / k for q in r]
a.bar(x, [q["spare"] / k for q in r], bottom=b, color="#e0a21a", width=.72, label="Would have been built with 4 weeks of spare chips")
b = [u + q["spare"] / k for u, q in zip(b, r)]
a.bar(x, [q["lost"] / k if q["lost"] > 500 else float("nan") for q in r], bottom=b, facecolor="white", edgecolor="#b8462c", hatch="////", width=.72, label="Still lost")
a.set_xticks(list(x)); a.set_xticklabels([("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(q["month"][5:]) - 1]) + ("\n" + q["month"][:4] if q["month"][5:] == "01" or i == 0 else "") for i, q in enumerate(r)])
a.set_ylabel("Thousand cars a month"); a.set_ylim(0, 235); a.grid(axis="y", color="#dfe6e1"); a.set_axisbelow(True)
a.spines[["top", "right", "left"]].set_visible(False); a.tick_params(length=0)
a.legend(loc="upper left", ncols=3, frameon=False)
a.set_title("Four weeks of spare chips would have covered the worst two months", loc="left", weight="bold")
fig.tight_layout(); fig.savefig(ROOT / "charts/shortage.png", dpi=130)
if __name__ == "__main__":
    print(json.dumps(res, indent=1))
