"""Learn from year one, test on year two, save results/: python src/run.py"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import stock as s


def prepare():
    u, one, names = s.load()
    y1, y2 = u[s.YEAR1].to_numpy(), u[s.YEAR2].to_numpy()
    w = s.weekly(y1)
    keep = (w > 0).sum(axis=1) >= 40                       # sold in at least 40 of the 52 weeks of year one
    p = pd.DataFrame({"name": names.reindex(u.index), "price": (one.value / one.units).reindex(u.index), "value": one.value.reindex(u.index).fillna(0),
                      "mean": w.mean(axis=1), "sd": w.std(axis=1, ddof=1)}, index=u.index)
    p["abc"] = s.abc(p.value)                              # classed among every product sold in year one
    p = p[keep].copy(); p["cv"] = p.sd / p["mean"]; p["xyz"] = s.xyz(p.cv)
    return p, w[keep], y2[keep], one.value.sum()


def window_quantile(w, weeks, q):
    """Units needed over the delivery time, as it really happened in year one."""
    c = np.cumsum(np.pad(w, ((0, 0), (1, 0))), axis=1)
    return np.quantile(c[:, weeks:] - c[:, :-weeks], q, axis=1)


def score(point, size, y2, cost, a, price):
    r = s.simulate(y2, np.ceil(point), size, a["delivery"] * 7)
    return {"units served": float(r["served"].sum() / y2.sum()), "sales value served": float((r["served"] * price).sum() / (y2.sum(axis=1) * price).sum()),
            "days short per product": float(r["short_days"].mean()),
            "stock at cost": float((r["stock"] * cost).sum()), "orders": int(r["orders"].sum())}


def frontier(p, w, y2, a):
    cost = (p.price * a["cost_share"]).to_numpy(); m, sd = p["mean"].to_numpy(), p.sd.to_numpy(); L = a["delivery"]
    size = s.order_size(m, cost, a); price = p.price.to_numpy()
    go = lambda point: score(point, size, y2, cost, a, price)
    return {"Same weeks of cover": {x: go(m * (L + x)) for x in (0, 1, 2, 3, 4, 5, 6, 8, 10)},
            "Textbook formula": {x: go(m * L + s.safety(m, sd, a, s.NormalDist().inv_cdf(x))) for x in (.5, .7, .8, .9, .95, .98, .99, .995, .999)},
            "Year-one record": {x: go(window_quantile(w, L, x)) for x in (.5, .7, .8, .9, .95, .98, 1)}}


def stock_at(curve, served):
    pts = sorted((v["sales value served"], v["stock at cost"]) for v in curve.values())
    x, y = zip(*pts)
    return float(np.interp(served, x, y)) if x[0] <= served <= x[-1] else None


if __name__ == "__main__":
    p, w, y2, total = prepare()
    a = s.BASE; f = frontier(p, w, y2, a)
    out = {"products": len(p), "share of year-one sales value": float(p.value.sum() / total), "classes": pd.crosstab(p.abc, p.xyz).to_dict("index"),
           "year two units / year one": float(y2.sum() / w.sum()), "rules": f, "tests": {}}
    for k, vals in dict(delivery=(2, 8), order_cost=(5, 50), holding=(.1, .3)).items():
        for v in vals:
            b = {**a, k: v}; g = frontier(p, w, y2, b); base = g["Same weeks of cover"][4]
            out["tests"][f"{k}={v}"] = {"four weeks": base, "textbook 95%": g["Textbook formula"][.95], "textbook stock at the same service": stock_at(g["Textbook formula"], base["sales value served"])}
    base = f["Same weeks of cover"][4]
    out["stock for the service of 4 weeks of cover"] = {k: stock_at(c, base["sales value served"]) for k, c in f.items()}
    json.dump(out, open(s.ROOT / "results/results.json", "w", encoding="utf8"), indent=1)
    p.assign(size=s.order_size(p["mean"], p.price * .5, a), safety=s.safety(p["mean"], p.sd, a)).to_csv(s.ROOT / "results/products.csv")
    fig, ax = plt.subplots(figsize=(9.5, 5.2)); ink = "#24404f"; plt.rcParams.update({"font.size": 12})
    for (k, c), col in zip(f.items(), ("#8fa3ae", "#d9822b", ink)):
        ax.plot([v["sales value served"] * 100 for v in c.values()], [v["stock at cost"] / 1000 for v in c.values()], "-o", color=col, lw=2.2, ms=6, label=k)
    ax.set_xlabel("Sales value served in year two, %"); ax.set_ylabel("Average stock at cost, £ thousand"); ax.set_ylim(0); ax.grid(axis="y", color="#dde4e8")
    ax.spines[["top", "right"]].set_visible(False); ax.legend(frameon=False, loc="lower right"); ax.set_title("The three rules need almost the same stock", loc="left", weight="bold")
    fig.tight_layout(); (s.ROOT / "charts").mkdir(exist_ok=True); fig.savefig(s.ROOT / "charts/rules.png", dpi=130)
    print({k: v for k, v in out.items() if k not in ("rules", "tests")})
    for k, c in f.items():
        print(k)
        for x, v in c.items(): print("  ", x, {n: round(z, 3) for n, z in v.items()})
    for k, v in out["tests"].items(): print(k, {n: ({q: round(z, 3) for q, z in m.items()} if isinstance(m, dict) else m) for n, m in v.items()})
