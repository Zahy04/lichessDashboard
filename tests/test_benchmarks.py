"""
Unit testy pro modul benchmarks.py.
Ověřují správné přiřazení ratingových skupin a strukturu vrácených dat.
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from benchmarks import get_benchmarks


@pytest.mark.parametrize(
    "rating, time_control, expected_group",
    [
        (800, "blitz", "600-1000"),
        (1100, "blitz", "1000-1200"),
        (1500, "blitz", "1400-1600"),
        (2500, "bullet", "2000+"), 
        (1500, "UnknownTC", "1400-1600"),
    ],
)
def test_get_benchmarks_groups(rating, time_control, expected_group):
    """cech if it return correct rating group"""
    _, _, _, group = get_benchmarks(rating, time_control)
    assert group == expected_group


def test_benchmarks_structure():
    """check correct structure of numbers"""
    cap, _, tac, _ = get_benchmarks(1500, "blitz")

    assert isinstance(cap, list)
    assert len(cap) == 4

    assert isinstance(tac, list)
    assert len(tac) == 3
