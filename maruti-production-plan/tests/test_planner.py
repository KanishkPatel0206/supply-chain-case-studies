"""The planner must reproduce answers worked out by hand or known from standard teaching examples."""
import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import forecast as fc
from planner import solve

RED = dict(workers0=80, stock0=1000, stock_end=500, pay=640, overtime_pay=6, hire=300, layoff=500, hold=2, short=5,
           material=10, buy=30, per_worker=40, hours_per_unit=4, overtime_limit=10, integer=True)
# A small workshop example from class. It matches only with an 8-hour day (40 pieces a worker).
SHOP = dict(workers0=60, stock0=800, stock_end=400, pay=24000, overtime_pay=180, hire=12000, layoff=18000, hold=80,
            short=200, material=400, buy=1150, per_worker=40, hours_per_unit=5, overtime_limit=15, integer=True)


@pytest.mark.parametrize("demand, change, cost", [
    ([1600, 3000, 3200, 3800, 2200, 2200], {}, 422660),
    ([1000, 3000, 3800, 4800, 2000, 1400], {}, 433080),
    ([1600, 3000, 3200, 3800, 2200, 2200], {"hire": 50, "layoff": 50}, 412770)])
def test_red_tomato(demand, change, cost):
    assert solve(demand, **{**RED, **change})["cost"] == pytest.approx(cost)


def test_workshop():
    assert solve([2200, 2400, 2600, 2800, 2600, 2400], **SHOP)["cost"] == pytest.approx(14934000)
    # The class answer allows no late orders; a high late cost has the same effect.
    assert solve([1200, 1800, 3200, 4500, 2800, 1500], **{**SHOP, "short": 1e6})["cost"] == pytest.approx(15477000)


def test_two_months_by_hand():
    # 10 workers make 10 each. Month 2 needs 120: build 20 early (hold 1 each) rather than use overtime at 5.
    p = solve([80, 120], workers0=10, stock0=0, stock_end=0, pay=10, overtime_pay=5, hire=999, layoff=999, hold=1,
              short=50, per_worker=10, overtime_limit=10)
    assert p["cost"] == pytest.approx(220) and p["made"] == pytest.approx([100, 100])


def test_plan_obeys_its_limits():
    d = [90, 150, 60, 200]
    p = solve(d, 10, 5, 5, 10, 5, 20, 20, 1, 9, per_worker=10, overtime_limit=2, capacity=140)
    assert (p["made"] <= 140 + 1e-6).all() and (p["overtime"] <= 2 * p["workers"] + 1e-6).all()
    net = 5 + np.cumsum(p["made"] - np.array(d))
    assert net == pytest.approx(p["stock"] - p["short"])


def test_forecasts_never_see_the_future():
    s = fc.load("sales")
    changed = {m: (v if m <= "2024-03" else 1) for m, v in s.items()}
    for name in fc.METHODS:
        assert fc.year_ahead(s, name, "2024-03") == pytest.approx(fc.year_ahead(changed, name, "2024-03"))


def test_perfect_pattern_is_forecast_perfectly():
    ms = fc.month_range("2022-04", 36)
    s = {m: 1000 + 10 * i + 50 * (int(m[5:]) % 3) for i, m in enumerate(ms)}
    assert fc.regression(dict(list(s.items())[:24]), 12) == pytest.approx(list(s.values())[24:])
