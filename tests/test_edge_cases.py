"""Randfälle: fast niemand verfügbar, kleinste und größte Gruppe, ein Jahr, Gleichstände, Reglerenden."""

import numpy as np

import ftd_constants as C
import ftd_evaluation as ev
import ftd_rules as R
import ftd_scenario as S


def test_even_total_outage_leaves_two_persons_available():
    world = S.make_world(13, 3, 100, 1)
    assert (world.free.sum(axis=2) == 2).all()
    for rule in C.RULES:
        assert R.check_plan(world, R.plan_of(rule, world, 1, 1.0))


def test_two_persons_work_everything():
    world = S.make_world(2, 2, 0, 1)
    for rule in C.RULES:
        s = ev.stats(world, R.plan_of(rule, world, 1, 0.0))
        assert s.points == (42.0, 42.0) and s.spread == 0.0 and s.repeats == 2


def test_exact_year_two_persons():
    year, proven = R.exact_year(np.zeros(2), np.ones((13, 2), bool), np.zeros((13, 2), bool))
    assert proven and year.all()


def test_slider_ends_run_through():
    for persons, years, outage in ((C.N_MIN, C.YEARS_MIN, C.OUT_MIN), (C.N_MAX, C.YEARS_MAX, C.OUT_MAX)):
        _, plans, result = ev.run(ev.Settings(persons, years, outage, C.KAPPAS[-1], C.SEED_MAX))
        assert plans["rota"].shape == (years, 13, persons)
        assert all(len(result[r].points) == persons and result[r].spread >= 0 for r in C.RULES)
        assert np.isclose(sum(result["account"].points), 2 * sum(C.WEIGHTS) * years)
    assert len(ev.rota_without_outage(2)) == C.N_MAX - C.N_MIN + 1
