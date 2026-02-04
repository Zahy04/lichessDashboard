"""
tests for data module
"""

import sys
import os
from datetime import datetime
import pytest
import pandas as pd


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from data import (
    calculate_win_rate,
    unique_dates,
    calculate_move_fifteen,
    analyze_tactics,
    capitalization_and_resourcefulness,
    analyze_time,
    analyze_endgame,
)


def generate_dummy_moves(count, eval_val=None, judgment=None):
    """crates dummy moves for evaluation"""
    moves = []
    for _ in range(count):
        move_data = {"move": "e4", "eval": eval_val}
        if judgment:
            move_data["judgment"] = {"name": judgment}
        moves.append(move_data)
    return moves


@pytest.mark.parametrize(
    "raw_data, expected_white_wr",
    [
        (
            [
                {"color": "white", "winner": "white", "moves": []},
                {"color": "white", "winner": "black", "moves": []},
            ],
            0.5,
        ),
        (
            [
                {"color": "white", "winner": "white", "moves": []},
                {"color": "white", "winner": "white", "moves": []},
            ],
            1.0,
        ),
        ([], 0.0), # empty data
    ],
)
def test_win_rate_scenarios(raw_data, expected_white_wr):
    """Tests various scenarios"""
    if not raw_data:
        df = pd.DataFrame(columns=["color", "winner", "moves"])
    else:
        df = pd.DataFrame(raw_data)

    results = calculate_win_rate(df)
    assert results["white_win_rate"] == expected_white_wr


@pytest.mark.parametrize(
    "dates_input, expected_count",
    [
        ([datetime(2023, 1, 1), datetime(2023, 1, 1), datetime(2023, 1, 2)], 2),
        ([datetime(2023, 1, 1), datetime(2023, 1, 2), datetime(2023, 1, 3)], 3),
    ],
)
def test_unique_dates_scenarios(dates_input, expected_count):
    """checks if it returns only non-duplicate dates"""
    df = pd.DataFrame({"date": dates_input})
    df_clean = unique_dates(df)
    assert len(df_clean) == expected_count



def test_calculate_move_fifteen():
    """checks eval after move 15"""
    moves_long = generate_dummy_moves(35, eval_val=100)
    data = [
        {"color": "white", "winner": "white", "opening": "Test", "moves": moves_long}
    ]
    df = pd.DataFrame(data)

    evals, white_df, _ = calculate_move_fifteen(df)
    assert evals["white_eval"] == 1.0  # 100 CP = 1.0
    assert not white_df.empty



def test_analyze_tactics():
    """checks detection of errors"""
    moves = [{"eval": 0, "judgment": {"name": "Blunder"}}, {"eval": 0}]
    data = [{"color": "white", "winner": "black", "moves": moves}]
    df = pd.DataFrame(data)

    results = analyze_tactics(df)
    assert results["user_avg_blunder"] == 1.0


def test_capitalization():
    """check capitalization"""
    moves = [{"eval": 250}]
    data = [{"color": "white", "winner": "white", "moves": moves}]
    df = pd.DataFrame(data)

    cap, _ = capitalization_and_resourcefulness(df)
    assert cap["games with 2+"] == 1
    assert cap["games won with 2+"] == 1


def test_time_management():
    """check time managment"""
    clocks = [100, 10, 99, 9]
    data = [{"color": "white", "winner": "white", "clocks": clocks}]
    df = pd.DataFrame(data)

    stats = analyze_time(df)
    assert stats["ahead"]["wins"] == 1


def test_endgame_empty():
    """check endgame empty"""
    moves = [{"move": "e4", "eval": 10}]
    data = [{"color": "white", "winner": "draw", "moves": moves}]
    df = pd.DataFrame(data)

    results = analyze_endgame(df)
    assert results is None or results.get("total_games", 0) == 0
