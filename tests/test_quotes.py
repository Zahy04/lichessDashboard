"""
Unit testy pro modul quotes.py.
Testují generování textových výstupů a správné formátování HTML stringů.
"""

import sys
import os
import pandas as pd

# Přidání cesty k src
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from quotes import (
    rate_opening_overall,
    opening_summary,
    capitalization_summary,
    resourcefulness_summary,
    endgame_summary,
    winrate_summary,
    tactics_summary,
    time_summary,
    radar_summary,
)



def test_rate_opening_overall():
    """check rate opening overral"""
    assert "Skvělá práce" in rate_opening_overall(0.8)
    assert "Musíme zapracovat" in rate_opening_overall(-1.5)


def test_opening_summary():
    """check generation of a summary for opeining"""
    evals = {"all_eval": 0.5, "white_eval": 0.5, "black_eval": 0.5}
    df = pd.DataFrame({"eval": [0.5]}, index=["Test Opening"])
    summary = opening_summary(evals, df, df)
    assert isinstance(summary, str)
    assert "Interpretace" in summary


def test_capitalization_summary():
    """check generation of a summary for cap"""
    summary = capitalization_summary(10, 8, 70)
    assert "Interpretace" in summary
    assert "80%" in summary


def test_resourcefulness_summary():
    """check generation of a summary for res"""
    summary = resourcefulness_summary(10, 5, 40)
    assert "Interpretace" in summary


def test_endgame_summary():
    """check generation of a summary for endgame"""
    stats = {
        "total_games": 10,
        "total_win_rate": 50,
        "winning_games": 5,
        "winning_win_rate": 80,
        "losing_games": 5,
        "losing_win_rate": 20,
    }
    summary = endgame_summary(stats)
    assert "Interpretace" in summary
    assert "50%" in summary


def test_winrate_summary():
    """check generation of a summary for winrate"""
    rates = {"all_win_rate": 0.6, "white_win_rate": 0.7, "black_win_rate": 0.5}
    summary = winrate_summary(rates)
    assert "60.0%" in summary


def test_tactics_summary():
    """check generation of a summary for tactics"""
    tactics = {"user_avg_blunder": 1.0, "opp_avg_blunder": 2.0}
    benchmarks = [5, 3, 1.5]
    summary = tactics_summary(tactics, benchmarks, "1500+")
    assert "Interpretace" in summary


def test_time_summary():
    """check generation of a summary time"""
    stats = {
        "ahead": {"total": 10, "wins": 8},
        "behind": {"total": 5, "wins": 1},
        "balanced": {"total": 0},
    }
    summary = time_summary(stats)
    assert "Interpretace" in summary


def test_radar_summary():
    """check generation of a summary radar graph"""
    categories = [
        "Time Management",
        "Tactics",
        "Endgame",
        "Opening",
        "Capitalization",
        "Resourcefulness",
    ]
    values = [80, 70, 60, 50, 40, 30]
    summary = radar_summary(values, categories)
    assert "Interpretace" in summary
    assert "Teoretik" in summary
