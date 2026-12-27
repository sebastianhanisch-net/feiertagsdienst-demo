"""Die drei Regeln und der exakte Vergleich für ein Jahr. Ein Plan ist ein bool-Feld (Jahre, Feiertage, Personen)."""

import numpy as np

import ftd_constants as C
from ftd_rng import SplitMix64

W = np.array(C.WEIGHTS)
F = len(C.HOLIDAYS)
HEAVY_FIRST = tuple(int(f) for f in np.argsort(-W, kind="stable"))   # schwerster Feiertag zuerst, bei Gleichstand der frühere


def lottery(world, seed: int) -> np.ndarray:
    """Je Feiertag zwei Personen zufällig unter den Verfügbaren."""
    rng = SplitMix64(seed * 7919 + 3)
    plan = np.zeros(world.free.shape, bool)
    for y in range(world.years):
        for f in range(F):
            candidates = [int(i) for i in np.flatnonzero(world.free[y, f])]
            for _ in range(C.PER_DAY):
                plan[y, f, candidates.pop(rng.below(len(candidates)))] = True
    return plan


def rota(world) -> np.ndarray:
    """Reihum-Liste mit Nachholen: je Platz die erste verfügbare Person der Liste, die diesen Feiertag noch nicht hat; wer Dienst hatte,
    geht ans Ende. Wer ausfällt, bleibt vorn."""
    queue = list(range(world.persons))
    plan = np.zeros(world.free.shape, bool)
    for y in range(world.years):
        for f in range(F):
            for _ in range(C.PER_DAY):
                i = next(i for i in queue if world.free[y, f, i] and not plan[y, f, i])
                plan[y, f, i] = True
                queue.remove(i)
                queue.append(i)
    return plan


def account_year(points, free, last, factor, kappa: float) -> np.ndarray:
    """Ein Jahr Punktekonto. Schwerster Feiertag zuerst; es bekommen ihn die Personen mit dem kleinsten Schlüssel
    Konto + kappa · Gewicht · (Faktor − 1). Wer den Feiertag im Vorjahr hatte, kommt erst dran, wenn sonst niemand verfügbar ist.
    Bei Gleichstand die kleinere Nummer."""
    stand = [float(x) for x in points]
    year = np.zeros(free.shape, bool)
    for f in HEAVY_FIRST:
        weight = float(W[f])
        candidates = [int(i) for i in np.flatnonzero(free[f])]
        candidates.sort(key=lambda i: (bool(last[f, i]), stand[i] + kappa * weight * (float(factor[f, i]) - 1.0), i))
        for i in candidates[: C.PER_DAY]:
            year[f, i] = True
            stand[i] += weight
    return year


def account(world, kappa: float = 0.0, factor=None) -> np.ndarray:
    """Punktekonto über alle Jahre. `factor` sind die gemeldeten Wünsche (Standard: die wahren)."""
    reported = world.factor if factor is None else factor
    plan = np.zeros(world.free.shape, bool)
    points = np.zeros(world.persons)
    last = np.zeros(world.free.shape[1:], bool)
    for y in range(world.years):
        plan[y] = account_year(points, world.free[y], last, reported, kappa)
        points = points + W @ plan[y]
        last = plan[y]
    return plan


def plan_of(rule: str, world, seed: int, kappa: float) -> np.ndarray:
    if rule == "lottery":
        return lottery(world, seed)
    if rule == "rota":
        return rota(world)
    return account(world, kappa)


def check_plan(world, plan) -> bool:
    """Jeder Platz besetzt, nur mit Verfügbaren."""
    return bool((plan.sum(axis=2) == C.PER_DAY).all() and not (plan & ~world.free).any())


def exact_year(points, free, last, time_limit: float = C.EXACT_TIME_LIMIT_S):
    """Ein Jahr als ganzzahliges Programm: kleinster Abstand zwischen höchstem und niedrigstem Konto nach diesem Jahr.

    Wer den Feiertag im Vorjahr hatte, ist gesperrt, soweit sonst noch zwei Personen bleiben. Ergebnis: (Jahresplan oder None, bewiesen)."""
    from scipy.optimize import Bounds, LinearConstraint, milp

    persons = len(points)
    allowed = free & ~last
    forced = np.zeros(free.shape, bool)
    for f in range(F):
        if allowed[f].sum() < C.PER_DAY:     # wer nicht gesperrt ist, muss ran; nur der Rest kommt aus den Gesperrten
            forced[f] = allowed[f]
            allowed[f] = free[f]
    n = F * persons
    double = 2 * W   # ganzzahlige Punkte: der Zielwert ist dann ganzzahlig
    start = 2 * np.asarray(points, float)
    rows, low, high = [], [], []
    for f in range(F):
        row = np.zeros(n + 2)
        row[f * persons : (f + 1) * persons] = 1
        rows.append(row), low.append(C.PER_DAY), high.append(C.PER_DAY)
    for i in range(persons):
        row = np.zeros(n + 2)
        row[i : n : persons] = double
        top = row.copy()
        top[n] = -1
        rows.append(top), low.append(-np.inf), high.append(-start[i])
        bottom = row.copy()
        bottom[n + 1] = -1
        rows.append(bottom), low.append(-start[i]), high.append(np.inf)
    upper = np.concatenate([allowed.ravel().astype(float), [1e5, 1e5]])
    cost = np.zeros(n + 2)
    cost[n], cost[n + 1] = 1, -1
    integrality = np.concatenate([np.ones(n), [1, 1]])
    result = milp(cost, constraints=LinearConstraint(np.array(rows), low, high), bounds=Bounds(np.concatenate([forced.ravel().astype(float), [0, 0]]), upper), integrality=integrality,
                  options={"time_limit": time_limit, "mip_rel_gap": 0.0})
    if result.x is None:
        return None, False
    year = (result.x[:n] > 0.5).reshape(F, persons)
    return year, result.status == 0
