"""Jede Zahl der README-Tabellen wird hier neu gerechnet."""

from pathlib import Path

import pytest

import ftd_constants as C
import ftd_evaluation as ev

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("outage,spreads,repeats", [(0, (14.5, 5.0, 1.5), (0.53, 0.0, 0.0)), (20, (14.5, 6.0, 1.8), (0.51, 0.11, 0.0)),
                                                    (40, (14.5, 6.7, 2.0), (0.52, 0.58, 0.0))])
def test_table_of_the_three_rules(outage, spreads, repeats):
    d = ev.distribution(30, 5, outage, 0.0, 1, worlds=1000)
    assert tuple(round(d[r]["mean_spread"], 1) for r in C.RULES) == spreads
    assert tuple(round(d[r]["mean_repeats"], 2) for r in C.RULES) == repeats
    row = f"| {outage} % | " + " | ".join(ev.num(v) for v in spreads) + " | " + " | ".join(ev.num(v, 2) for v in repeats) + " |"
    assert row in README


def test_rota_trap_numbers():
    free = ev.rota_without_outage(5)
    assert free[13] == (12.5, 8) and free[26] == (10.0, 8) and free[30] == (5.0, 0) and free[25][1] == free[27][1] == 4
    assert "| 13 | 12,5 | 8 |" in README and "| 26 | 10,0 | 8 |" in README and "| 30 | 5,0 | 0 |" in README


def test_wish_table():
    curve = ev.wish_curve(30, 5, 20, 1, worlds=200)
    assert [round(r["felt"]) for r in curve] == [237, 145, 139, 136, 133]
    assert [round(r["spread"], 1) for r in curve] == [1.8, 2.2, 2.3, 2.8, 3.6]
    for r in curve:
        assert f"| {ev.num(r['kappa'])} | {round(r['felt'])} | {ev.num(r['spread'])} |" in README


def test_lying_table():
    for (name, stored), (name2, computed) in zip(ev.LYING_TABLE, ev.lying()):
        assert name == name2 and computed == pytest.approx(stored, abs=0.006)
        assert f"| {name} | {ev.num(stored, 2)} |" in README


def test_assumptions_match_the_app():
    assert C.ASSUMPTIONS_MARKDOWN in README
