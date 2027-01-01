import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import shortage as s


def test_months_add_up_to_the_published_losses():
    i = 0
    for q in s.QUARTERS:
        n = len(s.span(q["first_month"], q["last_month"]))
        assert sum(s.LOSS[i:i + n]) == pytest.approx(q["cars_not_built"]); i += n
    assert sum(s.LOSS[:8]) == pytest.approx(270000) and sum(s.LOSS[8:20]) == pytest.approx(170000)


def test_spread_by_hand():
    assert s.spread([100, 80, 90], 30) == pytest.approx([0, 20, 10])
    assert s.spread([200, 80, 90], 10) == pytest.approx([0, 10, 0])


def test_every_lost_car_is_counted_once():
    for w in (0, 3, 7.5, 20):
        for x in (0, .3, 1):
            r = s.simulate(w, x)
            assert r["lost"] + r["saved"] == pytest.approx(sum(s.LOSS))
            for q, l in zip(r["rows"], s.LOSS):
                assert q["second"] + q["spare"] + q["lost"] == pytest.approx(l) and min(q["lost"], q["weeks_left"]) >= -1e-9


def test_spare_chips_are_never_used_twice():
    assert s.simulate(4)["saved"] == pytest.approx(4 * s.WEEK)
    assert s.simulate(50)["lost"] == pytest.approx(0) and s.simulate(50)["months_to_catch_up"] == 0


def test_catch_up_by_hand():
    r = s.simulate(0, 0, .05)
    assert (r["months_to_catch_up"] - 1) * .05 * s.NORMAL_END < r["lost"] <= r["months_to_catch_up"] * .05 * s.NORMAL_END
