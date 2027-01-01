"""Plants to stockyards to towns: the cheapest places for N stockyards."""
import csv
import math
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

DATA = Path(__file__).resolve().parents[1] / "data"
TOWNS = list(csv.DictReader(open(DATA / "towns.csv", encoding="utf8")))
XY = np.array([[float(t["lat"]), float(t["lon"])] for t in TOWNS])
SHARE = np.array([float(t["share"]) for t in TOWNS]); SHARE /= SHARE.sum()
CAN = np.array([i for i, t in enumerate(TOWNS) if t["can_hold_yard"] == "1"])

# FY2024-25, Maruti's releases and Integrated Report
DOMESTIC, EXPORTS, OEM = 1795259, 332585, 106422
BUILT = {"Haryana": 1309493, "Gujarat": 2102808 - 1309493}
BOUGHT = 146130                     # cars from outside the group; reported to be built by Toyota
BILL = 44134e6                      # delivery cost, INR
PLACE = {"Haryana": (28.353, 76.940), "Gujarat": (23.33, 72.03), "Toyota": (12.80, 77.38),
         "Kharkhoda": (28.879, 76.911), "Khoraj": (23.10, 72.25), "Port": (22.839, 69.722)}
EXTRA = 250000
ROAD, TRUNK, HUBS = 1.3, 0.6, 17    # road km per straight km; plant-to-yard rate against yard-to-town rate; hubs today


def km(a, b):
    a, b = np.radians(np.atleast_2d(a)), np.radians(np.atleast_2d(b))
    h = np.sin((a[:, None, 0] - b[None, :, 0]) / 2) ** 2 + np.cos(a[:, None, 0]) * np.cos(b[None, :, 0]) * np.sin((a[:, None, 1] - b[None, :, 1]) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(h)) * ROAD


def supply(new=None):
    """Cars each plant sends to dealers or the port. Cars for other makers are taken out of the two groups in proportion."""
    own = sum(BUILT.values()); s = {k: v - OEM * v / own for k, v in BUILT.items()}; s["Toyota"] = BOUGHT
    f = (DOMESTIC + EXPORTS) / sum(s.values()); s = {k: v * f for k, v in s.items()}
    if new:
        s[new] = EXTRA
    return s


def solve(n, new=None, exported=0.0, trunk=TRUNK, extra=True, fixed=None):
    """n yards. Returns weighted car-km (yard-to-town km count 1, trunk km count `trunk`) and the plan."""
    s = supply(new); names = list(s); cap = np.array(list(s.values()))
    e = EXTRA if new else 0
    dem = (DOMESTIC + e * (1 - exported)) * SHARE; port = EXPORTS + e * exported
    J, I, P = len(CAN), len(TOWNS), len(names)
    d1 = km([PLACE[p] for p in names], XY[CAN]) * trunk; dport = km([PLACE[p] for p in names], [PLACE["Port"]])[:, 0] * trunk
    d2 = km(XY[CAN], XY)
    # variables: y[j], x[j,i] share of town i served by yard j, f[p,j] cars, g[p] cars to the port; cars in thousands
    k = 1e3; nx, nf = J * I, P * J; N = J + nx + nf + P
    c = np.concatenate([np.zeros(J), (d2 * dem / k).ravel(), d1.ravel(), dport])
    r, q, v, lo, hi = [], [], [], [], []; row = 0

    def add(rows, cols, vals, l, h, m):
        nonlocal row
        r.append(np.asarray(rows) + row); q.append(cols); v.append(vals); lo.append(np.broadcast_to(l, m)); hi.append(np.broadcast_to(h, m)); row += m

    jj, ii = np.divmod(np.arange(nx), I)
    add(np.zeros(J, int), np.arange(J), np.ones(J), n, n, 1)
    add(ii, J + np.arange(nx), np.ones(nx), 1, 1, I)
    add(np.r_[np.arange(nx)] .repeat(2), np.c_[J + np.arange(nx), jj].ravel(), np.tile([1., -1.], nx), -np.inf, 0, nx)
    pp, fj = np.divmod(np.arange(nf), J)
    add(np.r_[jj, fj], np.r_[J + np.arange(nx), J + nx + np.arange(nf)], np.r_[-(dem / k)[ii], np.ones(nf)], 0, 0, J)
    add(np.r_[pp, np.arange(P)], np.r_[J + nx + np.arange(nf), J + nx + nf + np.arange(P)], np.ones(nf + P), cap / k, cap / k, P)
    add(np.zeros(P, int), J + nx + nf + np.arange(P), np.ones(P), port / k, port / k, 1)
    A = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(q))), shape=(row, N)).tocsr()
    lb, ub = np.zeros(N), np.r_[np.ones(J + nx), np.full(nf + P, np.inf)]
    if fixed is not None:
        lb[:J] = ub[:J] = np.isin(CAN, fixed)
    z = milp(c, constraints=LinearConstraint(A, np.concatenate(lo), np.concatenate(hi)), bounds=Bounds(lb, ub),
             integrality=np.r_[np.ones(J), np.zeros(N - J)], options={"mip_rel_gap": 1e-4, "time_limit": 240})
    if z.x is None:
        raise ValueError(z.message)
    x = z.x[J:J + nx].reshape(J, I); f = z.x[J + nx:J + nx + nf].reshape(P, J) * k; g = z.x[-P:] * k
    yards = CAN[z.x[:J] > .5]
    return {"cost": float(z.fun * k), "yards": yards, "serves": CAN[x.argmax(axis=0)], "flow": {p: f[a][z.x[:J] > .5] for a, p in enumerate(names)},
            "port": dict(zip(names, g)), "last_km": float((x * d2).sum(axis=0) @ SHARE), "gap": float(z.mip_gap or 0), "ok": z.status == 0}
