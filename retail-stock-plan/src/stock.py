"""Reorder rules learned from year one and tested on year two."""
from pathlib import Path
from statistics import NormalDist
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YEAR1 = pd.date_range("2009-12-01", "2010-11-29")       # 52 weeks
YEAR2 = pd.date_range("2010-11-30", "2011-11-28")       # the next 52 weeks
BASE = dict(delivery=4, service=0.95, order_cost=20.0, holding=0.20, cost_share=0.50)


def load():
    """Daily units per product (rows) and day (columns), with the average selling price in year one."""
    d = pd.read_csv(ROOT / "data/daily_sales.csv.gz", dtype={"code": str}, parse_dates=["day"])
    d = d[(d.day >= YEAR1[0]) & (d.day <= YEAR2[-1])]
    u = d.pivot(index="code", columns="day", values="units").reindex(columns=YEAR1.append(YEAR2)).fillna(0)
    one = d[d.day <= YEAR1[-1]].groupby("code")[["units", "value"]].sum()
    names = pd.read_csv(ROOT / "data/names.csv", dtype=str).set_index("code").name
    return u, one, names


def weekly(days):
    return days.reshape(len(days), -1, 7).sum(axis=2)


def abc(value):
    """A: the products that make the first 80% of sales value. B: up to 95%. C: the rest."""
    v = value.sort_values(ascending=False); before = v.cumsum().shift(fill_value=0) / v.sum()
    return pd.Series(np.where(before < .8, "A", np.where(before < .95, "B", "C")), index=v.index).reindex(value.index)


def xyz(cv):
    """X: steady week to week. Y: uneven. Z: very uneven. cv is spread divided by average."""
    return np.where(cv <= .5, "X", np.where(cv <= 1, "Y", "Z"))


def order_size(mean, cost, a):
    return np.maximum(1, np.round(np.sqrt(2 * mean * 52 * a["order_cost"] / (a["holding"] * cost))))


def safety(mean, sd, a, z=None):
    z = NormalDist().inv_cdf(a["service"]) if z is None else z
    return np.ceil(np.round(z * sd * np.sqrt(a["delivery"]), 6))


def simulate(demand, point, size, delivery_days, start=None):
    """Day by day: receive, sell what is there, then order when stock on hand and on order is at or below the point.
    Unmet demand is lost. Returns units served, days with unmet demand, average closing stock and orders, per product."""
    n, days = demand.shape
    hand = (point + size).astype(float) if start is None else start.astype(float).copy()
    due = np.zeros((n, days + delivery_days + 1)); on_order = np.zeros(n)
    served = np.zeros(n); short = np.zeros(n); stock = np.zeros(n); orders = np.zeros(n)
    for t in range(days):
        hand += due[:, t]; on_order -= due[:, t]
        sold = np.minimum(hand, demand[:, t]); hand -= sold; served += sold; short += demand[:, t] > sold
        gap = point - hand - on_order
        lots = np.where(gap >= 0, np.floor(gap / size) + 1, 0)
        due[:, t + delivery_days] += lots * size; on_order += lots * size; orders += lots > 0
        stock += hand
    return dict(served=served, short_days=short, stock=stock / days, orders=orders)
