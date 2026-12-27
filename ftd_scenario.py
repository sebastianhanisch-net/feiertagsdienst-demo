"""Eine Gruppe über mehrere Jahre: wer an welchem Feiertag verfügbar ist und wer was ungern arbeitet. Alles aus dem Zufalls-Seed."""

from dataclasses import dataclass

import numpy as np

import ftd_constants as C
from ftd_rng import SplitMix64


@dataclass(frozen=True)
class World:
    free: np.ndarray    # (Jahre, Feiertage, Personen) bool: verfügbar
    factor: np.ndarray  # (Feiertage, Personen) Wunschfaktor 0,5 / 1 / 2

    @property
    def years(self) -> int:
        return self.free.shape[0]

    @property
    def persons(self) -> int:
        return self.free.shape[2]


def factors_of(disliked: str, indifferent: str) -> list:
    """Wunschfaktor je Feiertag für eine ungeliebte und eine Gruppe, die wenig ausmacht."""
    return [C.DISLIKE if g == disliked else C.INDIFFERENT if g == indifferent else 1.0 for _, _, g in C.HOLIDAYS]


def make_world(persons: int, years: int, outage_percent: float, seed: int) -> World:
    """Wünsche und Ausfälle kommen aus getrennten Folgen: mehr Ausfall ändert die Wünsche nicht.

    Fallen an einem Feiertag weniger als zwei Personen nicht aus, werden zufällig welche verfügbar gemacht."""
    wishes = SplitMix64(seed * 7919 + 1)
    factor = np.ones((len(C.HOLIDAYS), persons))
    for i in range(persons):
        a = wishes.below(3)
        b = (a + 1 + wishes.below(2)) % 3
        factor[:, i] = factors_of(C.WISH_GROUPS[a], C.WISH_GROUPS[b])
    rng = SplitMix64(seed * 7919 + 2)
    share = outage_percent / 100.0
    free = np.array([[[rng.random() >= share for _ in range(persons)] for _ in C.HOLIDAYS] for _ in range(years)])
    for y in range(years):
        for f in range(len(C.HOLIDAYS)):
            while free[y, f].sum() < C.PER_DAY:
                free[y, f, rng.below(persons)] = True
    return World(free, factor)
