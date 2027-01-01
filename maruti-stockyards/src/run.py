"""Solve every case and save results/results.json: python src/run.py (about a minute)"""
import json
import time
from concurrent.futures import ProcessPoolExecutor
import network as n

SITES = {"today": None, "Kharkhoda": "Kharkhoda", "Gujarat": "Khoraj"}
EXPORT = (0.0, 0.25, 0.5, 0.75, 1.0)


def job(a):
    return a, n.solve(a[0], a[1], a[2], a[3])


def main():
    t = time.time()
    jobs = [(k, None, 0.0, n.TRUNK) for k in range(1, 26)] + [(k, s, e, n.TRUNK) for k in range(1, 26) for s in ("Kharkhoda", "Khoraj") for e in EXPORT]
    jobs += [(k, None, 0.0, tr) for tr in (0.4, 0.8) for k in range(1, 26)]
    jobs += [(n.HUBS, s, e, tr) for tr in (0.4, 0.8) for s in ("Kharkhoda", "Khoraj") for e in EXPORT]
    with ProcessPoolExecutor(10) as pool:
        got = dict(pool.map(job, jobs, chunksize=4))
    assert all(r["ok"] and r["gap"] < 2e-4 for r in got.values())
    rate = {tr: n.BILL / got[(n.HUBS, None, 0.0, tr)]["cost"] for tr in (0.4, 0.6, 0.8)}      # INR per car-km, from yard to town
    res = {"rate_per_car_km": rate, "cases": [], "solve_seconds": round(time.time() - t)}
    for (k, s, e, tr), r in got.items():
        cars = n.DOMESTIC + n.EXPORTS + (n.EXTRA if s else 0)
        res["cases"].append({"yards": k, "site": s, "exported": e, "trunk": tr, "crore": r["cost"] * rate[tr] / 1e7, "per_car": r["cost"] * rate[tr] / cars,
                             "last_km": r["last_km"], "at": r["yards"].tolist(), "serves": r["serves"].tolist(),
                             "flow": {p: [round(float(v)) for v in f] for p, f in r["flow"].items()}, "port": {p: round(float(v)) for p, v in r["port"].items()}})
    (n.DATA.parent / "results/results.json").write_text(json.dumps(res), encoding="utf8")
    return res


if __name__ == "__main__":
    r = main(); C = {(c["yards"], c["site"], c["exported"], c["trunk"]): c for c in r["cases"]}
    print(r["solve_seconds"], "s", r["rate_per_car_km"])
    for tr in (0.4, 0.6, 0.8): print(tr, [round(C[k, None, 0.0, tr]["crore"]) for k in range(1, 26)])
    print("last km", [round(C[k, None, 0.0, .6]["last_km"]) for k in range(1, 26)])
    for tr in (0.4, 0.6, 0.8): print(tr, "Kharkhoda minus Gujarat at 17", [round(C[17, "Kharkhoda", e, tr]["crore"] - C[17, "Khoraj", e, tr]["crore"], 1) for e in EXPORT])
    print("by yards at 0%", [round(C[k, "Kharkhoda", 0.0, .6]["crore"] - C[k, "Khoraj", 0.0, .6]["crore"]) for k in range(1, 26)])
    print("today 17", C[17, None, 0.0, .6]["crore"], "K", C[17, "Kharkhoda", 0.0, .6]["crore"], "G", C[17, "Khoraj", 0.0, .6]["crore"], C[17, "Khoraj", 0.0, .6]["port"])
    print([n.TOWNS[i]["town"] for i in C[17, None, 0.0, .6]["at"]], C[17, None, 0.0, .6]["flow"])
