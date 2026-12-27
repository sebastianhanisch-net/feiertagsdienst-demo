"""Die drei Regeln gegen Handrechnung (DEMO-PLAYBOOK §1b)."""

import numpy as np
import pytest

import ftd_constants as C
import ftd_evaluation as ev
import ftd_rules as R
import ftd_scenario as S

KARFREITAG, HEILIGABEND, SILVESTER = 0, 8, 11


def who(plan, year, holiday):
    return [int(i) for i in np.flatnonzero(plan[year, holiday])]


def test_holiday_table():
    assert len(C.HOLIDAYS) == 13 and sum(C.WEIGHTS) == 21.0 and C.PER_DAY == 2
    assert C.NAMES[HEILIGABEND] == "Heiligabend" and C.NAMES[SILVESTER] == "Silvester"


def test_rota_walks_down_the_list(gleich):
    plan = R.rota(gleich(30, 2))
    assert who(plan, 0, KARFREITAG) == [0, 1] and who(plan, 0, 1) == [2, 3]
    assert who(plan, 0, HEILIGABEND) == [16, 17]           # neunter Feiertag, Plätze 17 und 18
    assert who(plan, 1, KARFREITAG) == [26, 27] and who(plan, 1, 2) == [0, 1]   # 26 Plätze je Jahr, dann von vorn


def test_rota_with_26_persons_repeats_christmas_eve(gleich):
    plan = R.rota(gleich(26, 3))
    for y in range(3):
        assert who(plan, y, HEILIGABEND) == [16, 17]
    points = ev.stats(gleich(26, 3), plan)
    assert points.repeats == 4 and points.spread == 6.0    # je Jahr 3 gegen 1 Punkte


def test_rota_absent_person_stays_in_front(gleich):
    world = gleich(30, 1)
    free = world.free.copy()
    free[0, KARFREITAG, 0] = False
    plan = R.rota(S.World(free, world.factor))
    assert who(plan, 0, KARFREITAG) == [1, 2]
    assert who(plan, 0, 1) == [0, 3]                       # wer ausfiel, kommt beim nächsten Feiertag zuerst


def test_account_gives_heavy_days_first_to_the_lowest_account(gleich):
    plan = R.account(gleich(30, 1))
    assert who(plan, 0, HEILIGABEND) == [0, 1]             # schwerster zuerst, bei Gleichstand die kleinere Nummer
    assert who(plan, 0, SILVESTER) == [2, 3]
    assert who(plan, 0, 9) == [4, 5]                       # 1. Weihnachtstag (2,5)


def test_account_avoids_the_same_holiday_twice_in_a_row():
    free = np.ones((13, 2), bool)
    factor = np.ones((13, 2))
    last = np.zeros((13, 2), bool)
    last[HEILIGABEND, 0] = True
    free3 = np.ones((13, 3), bool)
    last3 = np.zeros((13, 3), bool)
    last3[HEILIGABEND, 0] = True
    year = R.account_year(np.zeros(3), free3, last3, np.ones((13, 3)), 0.0)
    assert not year[HEILIGABEND, 0]
    year = R.account_year(np.zeros(2), free, last, factor, 0.0)
    assert year[HEILIGABEND, 0]                            # sonst bliebe der Platz leer


def test_wishes_change_the_order():
    factor = np.ones((13, 4))
    factor[HEILIGABEND] = [2.0, 1.0, 0.5, 1.0]
    free, last = np.ones((13, 4), bool), np.zeros((13, 4), bool)
    ohne = R.account_year(np.zeros(4), free, last, factor, 0.0)
    mit = R.account_year(np.zeros(4), free, last, factor, 1.0)
    assert list(np.flatnonzero(ohne[HEILIGABEND])) == [0, 1]
    assert list(np.flatnonzero(mit[HEILIGABEND])) == [1, 2]     # Schlüssel 3, 0, -1,5, 0


def test_stats_by_hand(gleich):
    world = gleich(3, 2)
    factor = world.factor.copy()
    factor[HEILIGABEND, 0] = 2.0
    plan = np.zeros((2, 13, 3), bool)
    plan[0, HEILIGABEND, [0, 1]] = True
    plan[1, HEILIGABEND, [0, 2]] = True
    s = ev.stats(S.World(world.free, factor), plan)
    assert s.points == (6.0, 3.0, 3.0) and s.spread == 3.0 and s.repeats == 1
    assert s.felt == pytest.approx(2 * 3 * 2 + 3 + 3)


def test_every_rule_fills_every_slot_with_available_persons():
    for seed in range(20):
        world = S.make_world(13 + seed % 30, 4, 45, seed)
        for rule in C.RULES:
            plan = R.plan_of(rule, world, seed, 2.0)
            assert R.check_plan(world, plan), (seed, rule)


def test_worlds_are_deterministic_and_wishes_do_not_depend_on_outage():
    a, b = S.make_world(30, 5, 0, 3), S.make_world(30, 5, 40, 3)
    assert np.array_equal(a.factor, b.factor) and a.free.all()
    assert np.array_equal(S.make_world(30, 5, 40, 3).free, b.free)
    assert abs(b.free.mean() - 0.6) < 0.05
    for i in range(30):                                    # genau eine ungeliebte und eine Gruppe, die wenig ausmacht
        groups = {g for f, (_, _, g) in enumerate(C.HOLIDAYS) if a.factor[f, i] == 2.0}
        easy = {g for f, (_, _, g) in enumerate(C.HOLIDAYS) if a.factor[f, i] == 0.5}
        assert len(groups) == 1 and len(easy) == 1 and groups != easy and "" not in groups | easy
