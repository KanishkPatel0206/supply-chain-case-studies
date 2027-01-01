import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import network as n


def test_distance():
    # Delhi to Mumbai is about 1,150 km in a straight line.
    assert n.km([(28.652, 77.231)], [(19.073, 72.883)])[0, 0] / n.ROAD == pytest.approx(1150, rel=.02)


def test_one_yard_matches_trying_every_place():
    every = [n.solve(1, fixed=[j])["cost"] for j in n.CAN[::3]] + [n.solve(1, fixed=[j])["cost"] for j in n.solve(1)["yards"]]
    assert n.solve(1)["cost"] == pytest.approx(min(every), rel=1e-4)


def test_no_single_swap_improves_the_answer():
    best = n.solve(6); rng = np.random.default_rng(1); others = [j for j in n.CAN if j not in best["yards"]]
    for _ in range(25):
        trial = list(best["yards"]); trial[rng.integers(6)] = rng.choice(others)
        assert n.solve(6, fixed=trial)["cost"] >= best["cost"] * (1 - 2e-4)


@pytest.mark.parametrize("site,exported", [(None, 0), ("Kharkhoda", 0), ("Khoraj", .5)])
def test_every_car_is_counted(site, exported):
    r = n.solve(8, site, exported); s = n.supply(site)
    for p in s:
        assert r["flow"][p].sum() + r["port"][p] == pytest.approx(s[p], rel=1e-5)
    extra = n.EXTRA if site else 0
    assert sum(r["port"].values()) == pytest.approx(n.EXPORTS + extra * exported)
    assert sum(s.values()) == pytest.approx(n.DOMESTIC + n.EXPORTS + extra)
    assert len(r["yards"]) == 8 and set(r["serves"]) <= set(r["yards"])


def test_more_yards_never_cost_more():
    c = [n.solve(k)["cost"] for k in (2, 4, 8, 16)]
    assert c == sorted(c, reverse=True)


def test_published_totals():
    assert n.DOMESTIC + n.EXPORTS + n.OEM == 2234266 and sum(n.BUILT.values()) == 2102808
