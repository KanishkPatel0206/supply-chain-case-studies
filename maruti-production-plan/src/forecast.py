"""Forecast Maruti's monthly sales with simple, readable methods."""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

DATA = Path(__file__).resolve().parents[1] / "data"
# Months when sales did not reflect normal demand, as Maruti's own releases explain.
ABNORMAL = (["2020-03", "2020-04", "2020-05", "2020-06"]              # lockdown
            + ["2021-04", "2021-05", "2021-06"]                       # second Covid wave
            + ["2021-08", "2021-09", "2021-10", "2021-11", "2021-12",
               "2022-01", "2022-02", "2022-03"])                      # chip shortage


def load(name):
    with open(DATA / f"{name}_monthly.csv", encoding="utf8") as f:
        return {r["month"]: int(r["total"]) for r in csv.DictReader(f)}


def month_range(first, n):
    y, m = map(int, first.split("-"))
    return [f"{y + (m - 1 + k) // 12}-{(m - 1 + k) % 12 + 1:02d}" for k in range(n)]


def _design(months, origin):
    """Straight-line trend plus one effect for each calendar month."""
    X = np.zeros((len(months), 13))
    for i, s in enumerate(months):
        y, m = map(int, s.split("-"))
        X[i, 0] = (y - origin) * 12 + m
        X[i, m] = 1
    return X


def regression(hist, h):
    months = [m for m in hist if m not in ABNORMAL]
    origin = int(months[0][:4])
    b, *_ = np.linalg.lstsq(_design(months, origin), np.array([hist[m] for m in months], float), rcond=None)
    return _design(month_range(list(hist)[-1], h + 1)[1:], origin) @ b


def cleaned(hist):
    """History with abnormal months replaced by the regression's estimate, using history only."""
    months = [m for m in hist if m not in ABNORMAL]
    origin = int(months[0][:4])
    b, *_ = np.linalg.lstsq(_design(months, origin), np.array([hist[m] for m in months], float), rcond=None)
    fit = _design(list(hist), origin) @ b
    return np.array([fit[i] if m in ABNORMAL else hist[m] for i, m in enumerate(hist)], float)


def same_month_last_year(hist, h):
    v = list(hist.values())
    return np.array([v[-12 + k % 12] for k in range(h)], float)


def average_3(hist, h):
    return np.full(h, np.mean(list(hist.values())[-3:]))


def average_12(hist, h):
    return np.full(h, np.mean(list(hist.values())[-12:]))


def _fit(run, start):
    r = minimize(lambda p: run(np.clip(p, 0.001, 0.999))[0], start, method="Nelder-Mead",
                 options={"maxiter": 400, "xatol": 1e-3, "fatol": 1e3})
    return np.clip(r.x, 0.001, 0.999)


def holt(hist, h):
    y = cleaned(hist)

    def run(p):
        level, trend, sse = y[0], (y[12] - y[0]) / 12, 0.0
        for v in y[1:]:
            f = level + trend
            sse += (v - f) ** 2
            new = f + p[0] * (v - f)
            trend += p[1] * (new - level - trend)
            level = new
        return sse, level, trend
    _, level, trend = run(_fit(run, [0.3, 0.05]))
    return level + trend * np.arange(1, h + 1)


def holt_winters(hist, h):
    y = cleaned(hist)

    def run(p):
        level, trend = y[:12].mean(), (y[12:24].mean() - y[:12].mean()) / 12
        season, sse = list(y[:12] / level), 0.0
        for i, v in enumerate(y[12:], 12):
            f = (level + trend) * season[i % 12]
            sse += (v - f) ** 2
            new = p[0] * v / season[i % 12] + (1 - p[0]) * (level + trend)
            trend = p[1] * (new - level) + (1 - p[1]) * trend
            season[i % 12] = p[2] * v / new + (1 - p[2]) * season[i % 12]
            level = new
        return sse, level, trend, season
    _, level, trend, season = run(_fit(run, [0.3, 0.05, 0.2]))
    n = len(y)
    return np.array([(level + trend * (k + 1)) * season[(n + k) % 12] for k in range(h)])


METHODS = {"Same month last year": same_month_last_year, "Average of last 3 months": average_3,
           "Average of last 12 months": average_12, "Holt (trend)": holt,
           "Holt-Winters (trend and season)": holt_winters, "Regression (trend and month)": regression}


def upto(sales, last):
    return {m: v for m, v in sales.items() if m <= last}


def mape(actual, forecast):
    a = np.asarray(actual, float)
    return float(100 * np.mean(np.abs(a - forecast) / a))


def year_ahead(sales, method, last):
    """Forecast the 12 months after `last`, using nothing later than `last`."""
    return METHODS[method](upto(sales, last), 12)


def month_ahead(sales, method, months):
    ms = list(sales)
    return np.array([METHODS[method](upto(sales, ms[ms.index(m) - 1]), 1)[0] for m in months])
