"""The Maruti FY2024-25 case: inputs, the four plans, and what each would have cost."""
import numpy as np
import forecast as fc
from planner import solve

YEAR = fc.month_range("2024-04", 12)
SALES, MADE = fc.load("sales"), fc.load("production")
STOCK0 = 23006                                   # published, cars at 31 March 2024
BOUGHT = {"known": 152132, "real": 146130}       # cars from outside the group, FY2023-24 and FY2024-25
OTHER = {"known": 1380, "real": 1894}            # own-use and sample cars
EMPLOYEE_COST = 63016e6                          # published, group, FY2023-24, INR
CAR_VALUE = 13373e6 / 23006                      # worked out, INR per car in stock
JUNE = float(np.mean([12 * MADE[f"{y}-06"] / sum(MADE[m] for m in fc.month_range(f"{y}-04", 12)) for y in (2022, 2023)]))
DAYS = np.array([JUNE if m.endswith("-06") else 1.0 for m in YEAR])      # June holds the maintenance shutdown
CREW0 = sum(MADE[m] for m in fc.month_range("2023-04", 12)) / DAYS.sum()  # cars a month in normal time
PAY = EMPLOYEE_COST / 12 / CREW0                 # INR a month for the crew that makes one car a month
LABOUR = PAY * 12 / DAYS.sum()                   # INR of normal-time labour in one car

BASE = dict(holding=0.10, late=0.02, overtime=2.0, change=1.0, capacity=2_600_000, extra=0.20, safety=STOCK0)
RANGES = dict(holding=(0.06, 0.15), late=(0.01, 0.05), overtime=(1.5, 2.5), change=(0.5, 3.0),
              capacity=(2_400_000, 2_800_000), extra=(0.10, 0.30), safety=(0, 46012))


def plant_need(sales, which):
    """Cars the group's own plants must supply after bought-in cars."""
    return np.asarray(sales, float) + (OTHER[which] - BOUGHT[which]) / 12


def prices(a):
    return dict(pay=PAY, overtime_pay=a["overtime"] * LABOUR, hire=a["change"] * PAY, layoff=a["change"] * PAY,
                hold=CAR_VALUE * a["holding"] / 12, short=CAR_VALUE * a["late"])


def make(kind, need, a, crew0=CREW0, stock0=STOCK0, days=DAYS, exact=None):
    """Plan ahead. Stock is counted above the safety level, so the plan never means to use the safety stock."""
    p = prices(a); extra = a["extra"]
    if kind == "Follow demand":                  # as little extra stock as possible, crew changes, no overtime
        p["hold"] *= 50; extra = 0
    gap = stock0 - a["safety"]
    need = np.array(need, float)
    if gap < 0:
        need[0] -= gap
    q = solve(need, crew0, max(gap, 0), max(0, STOCK0 - a["safety"]), per_worker=days, overtime_limit=extra * days,
              capacity=a["capacity"] / 12 * days, steady=days if kind == "Steady" else None, **p)
    return q


def staff_for(made, a):
    """Cheapest crew, overtime and crew changes that can build a given schedule."""
    t = len(made)
    p = {**prices(a), "hold": 1e6, "short": 1e6}      # dear enough that output must follow the given schedule
    q = solve(np.array(made, float), CREW0, 0, 0, per_worker=DAYS[:t], overtime_limit=DAYS[:t], **p)
    assert np.allclose(q["made"], made, atol=1)
    return q


def outcome(q, need, a):
    """Cost of a schedule once real sales are known. Stock left over is credited at normal labour cost."""
    p = prices(a)
    net = STOCK0 + np.cumsum(q["made"] - np.asarray(need))
    parts = {"labour": p["pay"] * q["workers"].sum(), "overtime": p["overtime_pay"] * q["overtime"].sum(),
             "crew changes": p["hire"] * q["hired"].sum() + p["layoff"] * q["laid_off"].sum(),
             "holding stock": p["hold"] * np.maximum(net, 0).sum(), "late cars": p["short"] * np.maximum(-net, 0).sum(),
             "stock difference": -(net[-1] - STOCK0) * LABOUR}
    return {"total": float(sum(parts.values())), "parts": {k: float(v) for k, v in parts.items()}, "stock": net}


def replan(method, a):
    """Mixed plan, redone every month with the latest sales and the real stock."""
    real = plant_need([SALES[m] for m in YEAR], "real")
    crew, net, done = CREW0, float(STOCK0), []
    for t, m in enumerate(YEAR):
        hist = fc.upto(SALES, fc.month_range("2024-03", t + 1)[-1])
        need = plant_need(fc.METHODS[method](hist, 12 - t), "known")
        q = make("Mixed", need, a, crew, net, DAYS[t:])
        done.append([q[k][0] for k in ("made", "workers", "overtime", "hired", "laid_off")])
        crew = q["workers"][0]; net += q["made"][0] - real[t]
    return dict(zip(("made", "workers", "overtime", "hired", "laid_off"), np.array(done).T))


def compare(method, a):
    real = plant_need([SALES[m] for m in YEAR], "real")
    need = plant_need(fc.year_ahead(SALES, method, "2024-03"), "known")
    plans = {k: make(k, need, a) for k in ("Steady", "Follow demand", "Mixed")}
    plans["Mixed, redone monthly"] = replan(method, a)
    plans["Maruti's real output"] = staff_for([MADE[m] for m in YEAR], a)
    # The lowest possible cost: real sales known in advance, so no safety stock is needed.
    plans["Perfect forecast"] = solve(real, CREW0, STOCK0, 0, per_worker=DAYS, overtime_limit=DAYS,
                                      capacity=a["capacity"] / 12 * DAYS, closing=LABOUR, **prices(a))
    return {k: {**q, **outcome(q, real, a)} for k, q in plans.items()}
