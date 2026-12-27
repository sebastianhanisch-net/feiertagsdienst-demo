"""Gemeinsame Fixtures: eine Gruppe, in der niemand ausfällt und niemand Wünsche hat (von Hand nachrechenbar)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ftd_scenario import World  # noqa: E402


@pytest.fixture
def gleich():
    """Fabrik: n Personen, J Jahre, alle immer verfügbar, alle Wunschfaktoren 1."""
    def bauen(persons, years):
        return World(np.ones((years, 13, persons), bool), np.ones((13, persons)))

    return bauen
