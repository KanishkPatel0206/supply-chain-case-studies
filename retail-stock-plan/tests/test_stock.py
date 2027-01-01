import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import stock as s
from clean import drop_cancelled


def test_order_size_and_safety_stock_by_hand():
    a = dict(delivery=4, service=.95, order_cost=20, holding=.2, cost_share=.5)
    # 5,200 a year, cost 2 pounds: sqrt(2 * 5200 * 20 / 0.4) = 721.1
    assert s.order_size(np.array([100.]), np.array([2.]), a) == 721
    # 1.645 * 30 * sqrt(4) = 98.7
    assert s.safety(np.array([100.]), np.array([30.]), a) == 99


def test_simulation_by_hand():
    # Start with 10, sell 4 a day, order 10 when at or below 6, two days to arrive.
    r = s.simulate(np.full((1, 6), 4.), np.array([6.]), np.array([10.]), 2, np.array([10.]))
    # Closing stock 6 (order), 2, 8, 4 (order), 0, 6 (order).
    assert r["served"] == 24 and r["short_days"] == 0 and r["orders"] == 3 and r["stock"] == pytest.approx(26 / 6)


def test_unmet_demand_is_lost_and_counted():
    r = s.simulate(np.array([[5., 5., 5.]]), np.array([0.]), np.array([5.]), 2, np.array([5.]))
    assert r["served"] == 10 and r["short_days"] == 1


def test_abc_and_xyz():
    assert list(s.abc(pd.Series([80, 15, 5]))) == ["A", "B", "C"]
    assert list(s.xyz(np.array([.5, .9, 1.4]))) == ["X", "Y", "Z"]


def test_cancelled_sale_is_removed_once():
    f = lambda rows: pd.DataFrame(rows, columns=["customer", "code", "quantity", "date"])
    sales = f([(1, "a", 10, 1), (1, "a", 10, 2), (2, "a", 10, 3), (1, "a", 10, 9)])
    left, n = drop_cancelled(sales, f([(1, "a", -10, 4)]).rename(index={0: 99}))
    assert n == 1 and list(left.date) == [1, 3, 9]


def test_years_do_not_overlap():
    assert len(s.YEAR1) == len(s.YEAR2) == 364 and s.YEAR1[-1] < s.YEAR2[0]
