"""Checks on the Maruti case itself."""
import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import case, forecast as fc

R = case.compare("Same month last year", case.BASE)
REAL = case.plant_need([case.SALES[m] for m in case.YEAR], "real")


def test_real_output_row_uses_real_output():
    assert R["Maruti's real output"]["made"] == pytest.approx([case.MADE[m] for m in case.YEAR], abs=1)


def test_stock_with_real_output_ends_at_the_published_figure():
    # Published closing stock at 31 March 2025 is 35,810 cars.
    assert R["Maruti's real output"]["stock"][-1] == pytest.approx(35810, abs=50)


def test_every_plan_counts_cars_correctly():
    for r in R.values():
        assert r["stock"][-1] == pytest.approx(case.STOCK0 + r["made"].sum() - REAL.sum(), abs=1)
        assert r["total"] == pytest.approx(sum(r["parts"].values()))
        assert (r["made"] <= r["workers"] * case.DAYS + r["overtime"] + 1).all()


def test_knowing_the_future_is_never_worse():
    for change in [{}] + [{k: v} for k, ends in case.RANGES.items() for v in ends]:
        r = case.compare("Same month last year", {**case.BASE, **change})
        assert min(x["total"] for x in r.values()) == pytest.approx(r["Perfect forecast"]["total"]), change


def test_starting_crew_and_pay_reproduce_the_published_year():
    assert case.CREW0 * case.DAYS.sum() == pytest.approx(sum(case.MADE[m] for m in fc.month_range("2023-04", 12)))
    assert case.PAY * 12 * case.CREW0 == pytest.approx(case.EMPLOYEE_COST)


def test_replanning_does_not_peek():
    before = case.replan("Same month last year", case.BASE)["made"][:6]
    keep = dict(case.SALES)
    try:
        for m in case.YEAR[7:]:
            case.SALES[m] = 1
        assert case.replan("Same month last year", case.BASE)["made"][:6] == pytest.approx(before)
    finally:
        case.SALES.update(keep)
