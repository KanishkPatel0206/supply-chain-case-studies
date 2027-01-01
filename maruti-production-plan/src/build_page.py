"""Put the data and results into index.html: python src/build_page.py (after run.py)"""
import json
from pathlib import Path
import case, forecast as fc

ROOT = Path(__file__).resolve().parents[1]
r = json.loads((ROOT / "results/results.json").read_text(encoding="utf8"))
adj = lambda w: (case.OTHER[w] - case.BOUGHT[w]) / 12
rolling = {m: [[round(float(v)) for v in f(fc.upto(case.SALES, fc.month_range("2024-03", t + 1)[-1]), 12 - t)]
               for t in range(12)] for m, f in fc.METHODS.items()}
data = {"months": case.YEAR, "days": case.DAYS.tolist(), "sales": [case.SALES[m] for m in case.YEAR],
        "output": [case.MADE[m] for m in case.YEAR], "rolling": rolling, "chosen": r["chosen_on_FY2023-24"],
        "errors": r["forecast"]["year_ahead_error"],
        "inputs": {"june": case.JUNE, "crew0": case.CREW0, "pay": case.PAY, "labour": case.LABOUR, "car_value": case.CAR_VALUE,
                   "capacity": case.BASE["capacity"], "extra": case.BASE["extra"], "stock0": case.STOCK0,
                   "adj_known": adj("known"), "adj_real": adj("real")}}
REAL = "Maruti's real output"
p, best = r["plans"], r["plans"]["Perfect forecast"]["total"]
gap = lambda k: round((p[k]["total"] - best) / 1e7)
owed = round(-p["Mixed"]["stock"][-1], -2)
lesson = (f"<p>March's forecast was too low for the year. The cheapest plan built on it ends March 2025 owing about {owed:,.0f} cars, "
          f"and costs ₹{gap('Mixed')} crore more than the lowest possible cost.</p>"
          f"<p>Redoing the same plan every month, with the same simple forecast and the real stock count, cuts that extra cost to ₹{gap('Mixed, redone monthly')} crore. "
          f"This holds for every forecast we tried. It stops holding when crew changes are very expensive or the safety stock is large, so try those two sliders.</p>")
html = (ROOT / "page/template.html").read_text(encoding="utf8")
html = (html.replace("__DATA__", json.dumps(data)).replace("__LESSON__", lesson)
        .replace("__ENDSTOCK__", f"{p[REAL]['stock'][-1]:,.0f}"))
(ROOT / "index.html").write_text(html, encoding="utf8")
print("index.html", len(html) // 1024, "KB", gap("Mixed"), gap("Mixed, redone monthly"), owed)
