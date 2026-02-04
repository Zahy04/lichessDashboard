"""
Testy pro vizualizační modul graphs.py.
Ověřuje, že grafické funkce vrací validní Plotly objekty a nepadají na chybách.
"""

import sys
import os
from datetime import datetime
import pytest
import pandas as pd
import plotly.graph_objects as go

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from graphs import (
    rating_graph,
    winrate_graph,
    opening_graph,
    capitalization_graph,
    resourcefulness_graph,
    tactics_graph,
    endgame_graph,
    time_management_graph,
    radar_graph,
)



@pytest.fixture
def dummy_dates_df():
    """creates dummy dates"""
    return pd.DataFrame(
        {"date": [datetime(2023, 1, 1), datetime(2023, 1, 2)], "rating": [1500, 1520]}
    )


@pytest.fixture
def dummy_winrates():
    """creates data for winrates"""
    return {
        k: 0.5
        for k in [
            "all_win_rate",
            "white_win_rate",
            "black_win_rate",
            "all_draw_rate",
            "white_draw_rate",
            "black_draw_rate",
            "all_lost_rate",
            "white_lost_rate",
            "black_lost_rate",
        ]
    }


@pytest.fixture
def dummy_benchmarks():
    """creates dummy benchmarks"""
    return [50, 50, 50, 50]


@pytest.fixture
def dummy_tactics_benchmarks():
    """creates dummy benchmarks for tactics"""
    return [5, 3, 1]  # Inacc, Mistake, Blunder




def test_rating_graph(dummy_dates_df):
    """check rating graph"""
    fig = rating_graph(dummy_dates_df, "Blitz")
    assert isinstance(fig, go.Figure)
    assert len(fig.data) == 1


def test_winrate_graph(dummy_winrates):
    """check winrate win-rate."""
    fig = winrate_graph(dummy_winrates)
    assert isinstance(fig, go.Figure)
    assert len(fig.data) > 0


def test_opening_graph():
    """check opening graph"""
    evals = {"all_eval": 0.5, "white_eval": 0.6, "black_eval": 0.4}
    top_df = pd.DataFrame({"games_count": [10], "eval": [0.5]}, index=["Queens Gambit"])
    fig = opening_graph(evals, top_df, top_df)
    assert isinstance(fig, go.Figure)


def test_capitalization_graph(dummy_benchmarks):
    """check capitalization graph"""
    cap_dict = {
        "games with 4+": 10,
        "games won with 4+": 5,
        "games with 1.5+": 10,
        "games won with 1.5+": 5,
        "games with 2+": 10,
        "games won with 2+": 5,
        "games with 3+": 10,
        "games won with 3+": 5,
    }
    fig = capitalization_graph("Player", cap_dict, dummy_benchmarks, "1500+")
    assert isinstance(fig, go.Figure)


def test_resourcefulness_graph(dummy_benchmarks):
    """check resourcefulness graph"""
    res_dict = {
        "games with -1.5": 10,
        "games not lost with -1.5": 2,
        "games with -2": 10,
        "games not lost with -2": 2,
        "games with -3": 10,
        "games not lost with -3": 2,
        "games with -4": 10,
        "games not lost with -4": 2,
    }
    fig = resourcefulness_graph("Player", res_dict, dummy_benchmarks, "1500+")
    assert isinstance(fig, go.Figure)


def test_tactics_graph(dummy_tactics_benchmarks):
    """check tactics graph"""
    tactics = {
        "user_avg_blunder": 1,
        "opp_avg_blunder": 2,
        "user_avg_mistake": 2,
        "opp_avg_mistake": 3,
        "user_avg_inaccuracy": 3,
        "opp_avg_inaccuracy": 4,
    }
    fig = tactics_graph(tactics, dummy_tactics_benchmarks, "1500+")
    assert isinstance(fig, go.Figure)


def test_endgame_graph():
    """checks endgame graph"""
    stats = {
        "total_win_rate": 50,
        "winning_win_rate": 80,
        "losing_win_rate": 10,
        "equal_win_rate": 40,
        "total_games": 10,
        "winning_games": 5,
        "losing_games": 2,
        "equal_games": 3,
    }
    fig = endgame_graph(stats)
    assert isinstance(fig, go.Figure)


def test_time_graph():
    """check time graph"""
    stats = {
        "ahead": {"total": 10, "wins": 5, "draws": 3, "losses": 2},
        "behind": {"total": 5, "wins": 1, "draws": 1, "losses": 3},
        "balanced": {"total": 2, "wins": 1, "draws": 1, "losses": 0},
    }
    fig = time_management_graph(stats)
    assert isinstance(fig, go.Figure)


def test_radar_graph():
    """check radar graph"""
    all_stats = {
        "opening": {"all_eval": 0.5},
        "tactics": {
            "user_avg_inaccuracy": 2,
            "user_avg_mistake": 1,
            "user_avg_blunder": 0.5,
        },
        "endgame": {"total_win_rate": 50},
        "time": {
            "ahead": {"wins": 1, "draws": 1, "total": 2},
            "balanced": {"wins": 1, "draws": 0, "total": 1},
        },
        "cap_res": (
            {"games with 2+": 10, "games won with 2+": 5},
            {"games with -2": 10, "games not lost with -2": 2},
        ),
    }
    fig = radar_graph(all_stats)

    assert fig is not None
