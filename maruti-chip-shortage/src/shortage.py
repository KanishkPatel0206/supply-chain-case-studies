"""Maruti's chip shortage, August 2021 to June 2023: what spare chips or a second supplier would have saved."""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read(name):
    with open(DATA / name, encoding="utf8") as f:
        return list(csv.DictReader(f))


def span(first, last):
    y, m = map(int, first.split("-")); out = []
    while f"{y}-{m:02d}" <= last:
        out.append(f"{y}-{m:02d}"); y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


MADE = {r["month"]: int(r["total"]) for r in read("production_monthly.csv")}
QUARTERS = [{**r, "cars_not_built": int(r["cars_not_built"])} for r in read("published_losses.csv")]
WEEK = (MADE["2021-06"] + MADE["2021-07"]) / 61 * 7     # cars built in a normal week just before the shortage


def spread(made, loss):
    """Share a quarter's loss over its months: the plant aimed for one level output, and every month below it lost the gap."""
    low = sorted(made)
    for k in range(len(low), 0, -1):
        level = (loss + sum(low[:k])) / k
        if level >= low[k - 1]:
            break
    return [max(0.0, level - m) for m in made]


MONTHS, LOSS = [], []
for q in QUARTERS:
    ms = span(q["first_month"], q["last_month"])
    MONTHS += ms; LOSS += spread([MADE[m] for m in ms], q["cars_not_built"])
NORMAL_END = sum(MADE[m] + l for m, l in zip(MONTHS[-3:], LOSS[-3:])) / 3


def simulate(weeks=0, second=0.0, extra=0.05):
    """weeks: spare chips held when the shortage starts. second: share of chips from an unaffected supplier.
    extra: output above normal after June 2023, used to build the missed cars."""
    stock, rows = weeks * WEEK, []
    for m, loss in zip(MONTHS, LOSS):
        by_second = loss * second
        by_stock = min(stock, loss - by_second); stock -= by_stock
        rows.append({"month": m, "made": MADE[m], "second": by_second, "spare": by_stock,
                     "lost": loss - by_second - by_stock, "weeks_left": stock / WEEK})
    lost = sum(r["lost"] for r in rows)
    return {"rows": rows, "lost": lost, "saved": sum(LOSS) - lost,
            "first_lost": next((r["month"] for r in rows if r["lost"] > 0.5), None),
            "months_to_catch_up": 0 if lost < 0.5 else math.ceil(lost / (extra * NORMAL_END) - 1e-9) if extra else None}
