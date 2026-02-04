"""manage whole server, reacts to buttons, creates graphs"""

from dash import Input, Output, State, no_update
import plotly.graph_objects as go
from benchmarks import get_benchmarks
from data import (
    fetch_lichess_data,
    unique_dates,
    calculate_win_rate,
    calculate_move_fifteen,
    capitalization_and_resourcefulness,
    analyze_tactics,
    analyze_endgame,
    analyze_time,
)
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


def get_empty_figures(title=""):
    """dummy function creates empty figures"""
    layout = {"title": title}
    return [go.Figure(layout=layout) for _ in range(9)]


def _prepare_all_figures(df, username, rating, time_control):
    """helper function: creates all the graphs"""
    bench = get_benchmarks(rating, time_control)

    m15, white_df, black_df = calculate_move_fifteen(df)

    cap, res = capitalization_and_resourcefulness(df)

    stats_pkg = {
        "opening": m15,
        "tactics": analyze_tactics(df),
        "endgame": analyze_endgame(df),
        "time": analyze_time(df),
        "cap_stats": cap,
        "res_stats": res,
    }

    return (
        radar_graph(stats_pkg),
        rating_graph(unique_dates(df), time_control),
        winrate_graph(calculate_win_rate(df)),
        opening_graph(m15, white_df, black_df),
        capitalization_graph(username, cap, bench[0], bench[3]),
        resourcefulness_graph(username, res, bench[1], bench[3]),
        tactics_graph(stats_pkg["tactics"], bench[2], bench[3]),
        endgame_graph(stats_pkg["endgame"]),
        time_management_graph(stats_pkg["time"]),
    )


def update_dashboard(n_clicks, username, time_control, max_games):
    """handle cases and updates dashboard"""
    if n_clicks == 0:
        return (
            *get_empty_figures("Zadejte jméno hráče"),
            "Zadejte jméno a klikněte na Načíst.",
        )

    if not username:
        return (*get_empty_figures(), no_update, "⚠️ Prosím zadejte uživatelské jméno.")

    df, rating, message = fetch_lichess_data(username, time_control, max_games)

    if df is None:
        return (*get_empty_figures("Žádná data"), message)
    figures = _prepare_all_figures(
        df.sort_values(by="date"), username, rating, time_control
    )
    return (*figures, message)


def register_callbacks(app):
    """reacts on buttons and updates graphs"""
    app.callback(
        [
            Output("radar-graph", "figure"),
            Output("rating-graph", "figure"),
            Output("win_rate-graph", "figure"),
            Output("opening-graph", "figure"),
            Output("capitalization-graph", "figure"),
            Output("resourcefulness-graph", "figure"),
            Output("tactics-graph", "figure"),
            Output("endgame-graph", "figure"),
            Output("time_managment-graph", "figure"),
            Output("status-message", "children"),
        ],
        [Input("submit-button", "n_clicks")],
        [
            State("username-input", "value"),
            State("time-control-dropdown", "value"),
            State("games-count-slider", "value"),
        ],
    )(update_dashboard)
