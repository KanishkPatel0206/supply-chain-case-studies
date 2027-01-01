"""Aggregate production planning. One model solves the course examples and the Maruti plan."""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

NAMES = ("workers", "hired", "laid_off", "made", "stock", "short", "bought", "overtime")


def solve(demand, workers0, stock0, stock_end, pay, overtime_pay, hire, layoff, hold, short,
          per_worker, overtime_limit, hours_per_unit=1.0, material=0.0, buy=None, capacity=np.inf,
          integer=False, steady=None, closing=None):
    """Cheapest plan. per_worker, overtime_limit and capacity may be one number or one per month.

    steady: monthly pattern; made[t] must then equal one constant times steady[t], with no crew change after month 1.
    closing: value of a unit left at the end (and charge for a unit still owed), instead of a fixed closing stock.
    """
    T = len(demand); n = len(NAMES) * T
    ix = lambda name, t: NAMES.index(name) * T + t
    each = lambda v: np.broadcast_to(np.asarray(v, float), (T,))
    per_worker, overtime_limit, capacity = each(per_worker), each(overtime_limit), each(capacity)
    c = np.concatenate([np.full(T, float(k)) for k in
                        (pay, hire, layoff, material, hold, short, buy or 0, overtime_pay)])
    A, lo, hi = [], [], []

    def row(terms, a, b):
        r = np.zeros(n)
        for k, v in terms.items():
            r[k] += v
        A.append(r); lo.append(a); hi.append(b)

    for t in range(T):
        crew = {ix("workers", t): 1, ix("hired", t): -1, ix("laid_off", t): 1}
        flow = {ix("made", t): 1, ix("bought", t): 1, ix("stock", t): -1, ix("short", t): 1}
        if t:
            crew[ix("workers", t - 1)] = -1
            flow[ix("stock", t - 1)] = 1; flow[ix("short", t - 1)] = -1
        row(crew, 0 if t else workers0, 0 if t else workers0)
        need = demand[t] - (0 if t else stock0)
        row(flow, need, need)
        row({ix("made", t): 1, ix("workers", t): -per_worker[t], ix("overtime", t): -1 / hours_per_unit}, -np.inf, 0)
        row({ix("overtime", t): 1, ix("workers", t): -overtime_limit[t]}, -np.inf, 0)
        if steady is not None and t:
            row({ix("made", t): 1 / steady[t], ix("made", 0): -1 / steady[0]}, 0, 0)
            row({ix("workers", t): 1, ix("workers", 0): -1}, 0, 0)
    lb, ub = np.zeros(n), np.full(n, np.inf)
    lb[ix("stock", T - 1)] = stock_end
    if closing is None:
        ub[ix("short", T - 1)] = 0
    else:
        c[ix("stock", T - 1)] -= closing; c[ix("short", T - 1)] += closing
    for t in range(T):
        ub[ix("made", t)] = capacity[t]
        if buy is None:
            ub[ix("bought", t)] = 0
    r = milp(c, constraints=LinearConstraint(np.array(A), lo, hi), bounds=Bounds(lb, ub),
             integrality=np.full(n, int(integer)), options={"time_limit": 30})
    if not r.success:
        raise ValueError(f"no plan possible: {r.message}")
    return {"cost": float(r.fun), **{k: r.x[i * T:(i + 1) * T] for i, k in enumerate(NAMES)}}
