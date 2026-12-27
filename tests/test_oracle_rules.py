"""Orakel: der exakte Löser gegen eine dynamische Programmierung über alle erreichbaren Kontostände, die Regeln gegen
unabhängig geschriebene zweite Fassungen."""

from collections import deque
from itertools import combinations

import numpy as np
import pytest

import ftd_constants as C
import ftd_rules as R
import ftd_scenario as S


def best_spread_by_dp(points, free, last=None):
    """Kleinster Abstand nach einem Jahr: alle erreichbaren Kontovektoren (in halben Punkten) Feiertag für Feiertag."""
    states = {tuple(int(round(2 * p)) for p in points)}
    for f, weight in enumerate(C.WEIGHTS):
        step = int(round(2 * weight))
        available = [i for i in range(len(points)) if free[f, i]]
        pairs = list(combinations(available, 2))
        if last is not None:     # Vorjahressperre: so wenige Gesperrte wie möglich
            fewest = min(int(last[f, a]) + int(last[f, b]) for a, b in pairs)
            pairs = [(a, b) for a, b in pairs if int(last[f, a]) + int(last[f, b]) == fewest]
        new = set()
        for s in states:
            for a, b in pairs:
                t = list(s)
                t[a] += step
                t[b] += step
                new.add(tuple(t))
        states = new
    return min(max(s) - min(s) for s in states) / 2


@pytest.mark.parametrize("seed", range(4))
def test_exact_year_against_dp(seed):
    rng = np.random.default_rng(seed)
    persons = 3 + seed % 2
    free = rng.random((13, persons)) > 0.2
    for f in range(13):
        while free[f].sum() < 2:
            free[f, rng.integers(persons)] = True
    points = rng.integers(0, 8, persons) / 2
    year, proven = R.exact_year(points, free, np.zeros((13, persons), bool))
    assert proven
    after = points + np.array(C.WEIGHTS) @ year
    assert (year.sum(axis=1) == 2).all() and not (year & ~free).any()
    assert after.max() - after.min() == pytest.approx(best_spread_by_dp(points, free))


@pytest.mark.parametrize("seed", range(6))
def test_exact_year_with_last_year_lock_against_dp(seed):
    rng = np.random.default_rng(100 + seed)
    persons = 4
    free = rng.random((13, persons)) > 0.25
    for f in range(13):
        while free[f].sum() < 2:
            free[f, rng.integers(persons)] = True
    last = rng.random((13, persons)) > 0.5
    points = rng.integers(0, 8, persons) / 2
    year, proven = R.exact_year(points, free, last)
    assert proven and (year.sum(axis=1) == 2).all() and not (year & ~free).any()
    for f in range(13):          # nur so viele Gesperrte wie nötig
        assert (year[f] & last[f]).sum() == max(0, 2 - int((free[f] & ~last[f]).sum()))
    after = points + np.array(C.WEIGHTS) @ year
    assert after.max() - after.min() == pytest.approx(best_spread_by_dp(points, free, last))


def rota_second(world):
    queue = deque(range(world.persons))
    plan = np.zeros(world.free.shape, bool)
    for y in range(world.years):
        for f in range(13):
            skipped, chosen = deque(), []
            while len(chosen) < 2:
                i = queue.popleft()
                (chosen if world.free[y, f, i] else skipped).append(i)
            queue.extendleft(reversed(skipped))
            queue.extend(chosen)
            plan[y, f, chosen] = True
    return plan


def account_second(world, kappa):
    plan = np.zeros(world.free.shape, bool)
    points = np.zeros(world.persons)
    order = sorted(range(13), key=lambda f: -C.WEIGHTS[f])
    for y in range(world.years):
        for f in order:
            for _ in range(2):
                options = [i for i in range(world.persons) if world.free[y, f, i] and not plan[y, f, i]]
                key = {i: (y > 0 and plan[y - 1, f, i], points[i] + kappa * C.WEIGHTS[f] * (world.factor[f, i] - 1), i) for i in options}
                i = min(options, key=key.get)
                plan[y, f, i] = True
            points[plan[y, f]] += C.WEIGHTS[f]
    return plan


@pytest.mark.parametrize("seed", range(30))
def test_rota_and_account_against_second_versions(seed):
    world = S.make_world(13 + seed, 4, 10 * (seed % 5), seed)
    assert np.array_equal(R.rota(world), rota_second(world))
    for kappa in (0.0, 1.0):
        assert np.array_equal(R.account(world, kappa), account_second(world, kappa))
