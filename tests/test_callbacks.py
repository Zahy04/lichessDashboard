# @generated [partially] Gemini 2.0: prompt: vytvor testy s vyuzitim mockovani
# pro API volani
"""
tests for callbacks module
"""

import sys
import os
from datetime import datetime
from unittest.mock import patch
import pytest
import pandas as pd
import plotly.graph_objects as go

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from callbacks import update_dashboard


@pytest.fixture
def dummy_full_df():
    """crates dataframe that goes through the whole process"""
    return pd.DataFrame(
        {
            "date": [datetime(2023, 1, 1), datetime(2023, 1, 2)],
            "rating": [1500, 1510],
            "color": ["white", "black"],
            "winner": ["white", "black"],
            "moves": [[{"eval": 100}], [{"eval": -100}]],
            "opening": ["A00", "B00"],
            "clocks": [[100, 100, 90, 90], [100, 100, 90, 90]],
        }
    )


def test_callback_no_clicks():
    """Tests state before clicking (n_clicks=0)."""
    outputs = update_dashboard(0, "User", "blitz", 10)
    assert len(outputs) == 10
    assert "Zadejte jméno" in outputs[-1]


def test_callback_empty_username():
    """tests clicking withoug username"""
    outputs = update_dashboard(1, "", "blitz", 10)
    assert "Prosím zadejte" in outputs[-1]


@patch("callbacks.fetch_lichess_data")
def test_callback_success(mock_fetch, dummy_full_df):
    """Tests succesful process of callback"""

    mock_fetch.return_value = (dummy_full_df, 1500, "OK")

    outputs = update_dashboard(1, "TestUser", "blitz", 10)

    assert len(outputs) == 10
    for i in range(9):
        assert isinstance(outputs[i], go.Figure)
    assert outputs[-1] == "OK"


@patch("callbacks.fetch_lichess_data")
def test_callback_api_error(mock_fetch):
    """Tests api error"""
    mock_fetch.return_value = (None, None, "Uživatel nenalezen")

    outputs = update_dashboard(1, "NonExistent", "blitz", 10)

    assert isinstance(outputs[0], go.Figure)
    assert outputs[-1] == "Uživatel nenalezen"
