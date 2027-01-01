"""Rebuild every result: python src/run.py"""
import json
from pathlib import Path
import numpy as np
import case, forecast as fc

OUT = Path(__file__).resolve().parents[1] / "results"


def tidy(x):
    if isinstance(x, dict): return {k: tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [tidy(v) for v in x]
    if isinstance(x, (float, np.floating)): return round(float(x), 4) if abs(x) < 1000 else round(float(x))
    return x


def forecasts():
    s = fc.load("sales"); year, month = {}, {}
    for y in (2023, 2024, 2025):
        ms = fc.month_range(f"{y}-04", 12); a = [s[m] for m in ms]
        year[f"FY{y}-{y - 1999}"] = {k: fc.mape(a, fc.year_ahead(s, k, f"{y}-03")) for k in fc.METHODS}
    for label, ms in (("FY2023-24", fc.month_range("2023-04", 12)), ("FY2024-25", case.YEAR),
                      ("April 2025 to November 2026", fc.month_range("2025-04", 20))):
        month[label] = {k: fc.mape([s[m] for m in ms], fc.month_ahead(s, k, ms)) for k in fc.METHODS}
    return {"year_ahead_error": year, "month_ahead_error": month}


def main():
    f = forecasts()
    chosen = min(f["year_ahead_error"]["FY2023-24"], key=f["year_ahead_error"]["FY2023-24"].get)
    base = case.compare(chosen, case.BASE)
    sens = {}
    for k, ends in case.RANGES.items():
        for v in ends:
            sens[f"{k}={v:g}"] = {n: r["total"] for n, r in case.compare(chosen, {**case.BASE, k: v}).items()}
    by_method = {m: {n: r["total"] for n, r in case.compare(m, case.BASE).items()} for m in fc.METHODS}
    res = {"forecast": f, "chosen_on_FY2023-24": chosen, "months": case.YEAR,
           "inputs": dict(june=case.JUNE, crew0=case.CREW0, pay=case.PAY, labour=case.LABOUR, car_value=case.CAR_VALUE, **case.BASE),
           "plans": base, "sensitivity": sens, "by_forecast": by_method}
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(tidy(res), indent=1), encoding="utf8")
    return res


if __name__ == "__main__":
    r = main()
    print(r["chosen_on_FY2023-24"], tidy(r["inputs"]))
    for n, p in r["plans"].items():
        print(f"{n:24}{p['total']/1e7:9.0f} cr", {k: round(v / 1e7) for k, v in p["parts"].items()}, "stock", int(min(p["stock"])), int(max(p["stock"])), int(p["stock"][-1]))
        print("    ", [int(x / 1000) for x in p["made"]])
    for k, v in r["sensitivity"].items(): print(f"{k:20}", {n: round(x / 1e7) for n, x in v.items()})
    print({k: {n: round(x / 1e7) for n, x in v.items()} for k, v in r["by_forecast"].items()})
