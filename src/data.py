"""
module for fetching data from Lichess API and calculates data for graphs
"""

import json
from datetime import datetime
import requests
import pandas as pd
import numpy as np
import chess

try:
    from apitoken import API_TOKEN
except ImportError:
    API_TOKEN = None


def _get_user_color(game, username):
    """get user color"""
    white_player = game.get("players", {}).get("white", {})
    is_white = white_player.get("user", {}).get("name", "").lower() == username.lower()
    return "white" if is_white else "black"


def _parse_moves_with_eval(moves_list, analysis_list):
    """parse moves with eval"""
    moves_with_eval = []
    for i, move in enumerate(moves_list):
        eval_val, judgment = None, None
        if i < len(analysis_list):
            node = analysis_list[i]
            eval_val = (
                node.get("eval")
                if "eval" in node
                else (f"Mat {node['mate']}" if "mate" in node else None)
            )
            judgment = node.get("judgment")
        moves_with_eval.append({"move": move, "eval": eval_val, "judgment": judgment})
    return moves_with_eval


# @generated [partially] Gemini 2.0: prompt: kostra funkce a API volani
def fetch_lichess_data(username, time_control, max_games):
    """function for fetching data from lichess api"""
    headers = {"Accept": "application/x-ndjson"}
    if API_TOKEN:
        headers["Authorization"] = f"Bearer {API_TOKEN}"
    try:
        profile = requests.get(
            f"https://lichess.org/api/user/{username}",
            headers={"Accept": "application/json"},
            timeout=10,
        )
        if profile.status_code == 404:
            return None, None, "Uživatel nenalezen."
        rating = (
            profile.json().get("perfs", {}).get(time_control, {}).get("rating", "N/A")
        )
    except (requests.RequestException, ValueError):
        rating = "N/A"

    params = {
        "max": max_games,
        "perfType": time_control,
        "opening": "true",
        "moves": "true",
        "clocks": "true",
        "evals": "true",
        "literate": "true",
    }

    try:
        res = requests.get(
            f"https://lichess.org/api/games/user/{username}",
            params=params,
            headers=headers,
            timeout=15,
        )
        if res.status_code == 429:
            return None, None, "Rate Limit. Počkejte."
        res.raise_for_status()

        games_data = []
        for line in res.text.strip().split("\n")[:max_games]:
            if not line:
                continue
            game = json.loads(line)
            if "players" not in game:
                continue

            color = _get_user_color(game, username)
            moves_processed = _parse_moves_with_eval(
                game.get("moves", "").split(" "), game.get("analysis", [])
            )

            games_data.append(
                {
                    "id": game["id"],
                    "date": datetime.fromtimestamp(game["createdAt"] / 1000),
                    "rating": game["players"][color].get("rating"),
                    "winner": game.get("winner", "draw"),
                    "color": color,
                    "opening": str(
                        game.get("opening", {}).get("name", "Unknown")
                    ).split(":", 1)[0],
                    "moves": moves_processed,
                    "clocks": game.get("clocks", []),
                }
            )

        return (
            (pd.DataFrame(games_data), rating, "OK")
            if games_data
            else (None, rating, "Žádné hry.")
        )
    except requests.RequestException as e:
        return None, None, f"Chyba: {str(e)}"


def unique_dates(df):
    """
    removes duplicite dates and keep just the last
    """
    df = df.sort_values("date")
    df["date"] = df["date"].dt.date
    return df.drop_duplicates(subset="date", keep="last")


def calculate_win_rate(df):
    """calculates winrate"""
    res = {}
    for color in ["white", "black", "all"]:
        sub = df if color == "all" else df[df["color"] == color]
        total = len(sub)
        if total == 0:
            res.update(
                {
                    f"{color}_win_rate": 0,
                    f"{color}_draw_rate": 0,
                    f"{color}_lost_rate": 0,
                }
            )
            continue
        # picks subset of games where user is winner with color
        wins = len(sub[sub["winner"] == (sub["color"] if color == "all" else color)])
        draws = len(sub[sub["winner"] == "draw"])
        res[f"{color}_win_rate"] = wins / total
        res[f"{color}_draw_rate"] = draws / total
        res[f"{color}_lost_rate"] = 1 - (wins / total) - (draws / total)
    return res


def _get_eval_from_move(game, move_idx=29):
    """Helper to extract and normalize eval from a specific move."""
    moves = game.get("moves", [])
    if len(moves) < move_idx + 1:
        # Game too short, use winner/loser as proxy for eval
        return 300 if game["color"] == game["winner"] else -300

    val = moves[move_idx].get("eval")
    if val is None:
        return None

    if isinstance(val, (int, float)):
        return min(300, max(-300, val))
    if isinstance(val, str) and "Mat" in val:
        mate_val = int(val.split(" ")[1])
        return 300 if mate_val > 0 else -300
    return None


def calculate_move_fifteen(df):
    """Calculates opening eval and top openings."""
    stats = {"white": {"sum": 0.0, "count": 0}, "black": {"sum": 0.0, "count": 0}}

    # Picks top 5 opening by a user for each color
    top_dfs = {
        "white": df[df["color"] == "white"]["opening"]
        .value_counts()
        .head(5)
        .to_frame("games_count"),
        "black": df[df["color"] == "black"]["opening"]
        .value_counts()
        .head(5)
        .to_frame("games_count"),
    }
    for d in top_dfs.values():
        d["eval_sum"] = 0.0
        d["eval_count"] = 0

    for game in df.to_dict("records"):
        val = _get_eval_from_move(game)
        if val is None:
            continue

        color = game["color"]
        # Standardize: positive is good for current player
        adj_val = val if color == "white" else -val
        stats[color]["sum"] += adj_val
        stats[color]["count"] += 1

        if game["opening"] in top_dfs[color].index:
            top_dfs[color].loc[game["opening"], "eval_sum"] += val
            top_dfs[color].loc[game["opening"], "eval_count"] += 1

    # Finalize dataframes
    for color in ["white", "black"]:
        top_dfs[color]["eval"] = top_dfs[color]["eval_sum"] / (
            # replace (0,1) to be safe before dividing by zero
            top_dfs[color]["eval_count"].replace(0, 1)
            * 100
        )
        top_dfs[color]["eval"] = top_dfs[color]["eval"].fillna(0)

    all_c = stats["white"]["count"] + stats["black"]["count"]
    results = {
        "all_eval": (
            (stats["white"]["sum"] + stats["black"]["sum"]) / (all_c * 100)
            if all_c > 0
            else 0
        ),
        "white_eval": (
            stats["white"]["sum"] / (stats["white"]["count"] * 100)
            if stats["white"]["count"] > 0
            else 0
        ),
        "black_eval": (
            stats["black"]["sum"] / (stats["black"]["count"] * 100)
            if stats["black"]["count"] > 0
            else 0
        ),
    }

    return results, top_dfs["white"], top_dfs["black"]


def _parse_eval_to_float(val):
    """
    Helper function for evaluation transfer
    unlclidng checkmates.
    """
    if val is None:
        return None
    if isinstance(val, str) and "Mat" in val:
        return -300.0 if "-" in val else 300.0
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def capitalization_and_resourcefulness(df):
    """
    analyze capitalization and resourcefulness
    """
    capitalization = {f"games with {t:g}+": 0 for t in [1.5, 2, 3, 4]}
    capitalization.update({f"games won with {t:g}+": 0 for t in [1.5, 2, 3, 4]})

    resourcefulness = {f"games with {t:g}": 0 for t in [-1.5, -2, -3, -4]}
    resourcefulness.update(
        {f"games not lost with {t:g}": 0 for t in [-1.5, -2, -3, -4]}
    )

    for game in df.to_dict("records"):
        is_white = game.get("color") == "white"
        won_game = game.get("color") == game.get("winner")
        not_lost = won_game or game.get("winner") == "draw"

        # Sets for knowing which criterion was fullfiled and for faster exit
        triggered_caps = set()
        triggered_res = set()

        for move in game.get("moves", []):
            raw_val = _parse_eval_to_float(move.get("eval"))
            if raw_val is None:
                continue

            # If black reverse eval (negative is good)
            curr_eval = raw_val / 100.0 if is_white else raw_val / -100.0

            # check for only those levels that were not still triggered
            for t in [t for t in [1.5, 2, 3, 4] if t not in triggered_caps]:
                if curr_eval >= t:
                    label = f"{t:g}+"
                    capitalization[f"games with {label}"] += 1
                    if won_game:
                        capitalization[f"games won with {label}"] += 1
                    triggered_caps.add(t)

            # check for only those levels that were not still triggered
            for t in [t for t in [-1.5, -2, -3, -4] if t not in triggered_res]:
                if curr_eval <= t:
                    label = f"{t:g}"
                    resourcefulness[f"games with {label}"] += 1
                    if not_lost:
                        resourcefulness[f"games not lost with {label}"] += 1
                    triggered_res.add(t)

    return capitalization, resourcefulness


def analyze_tactics(df):
    """
    analyze the average count of mistakes, blunders and
    innaccuracies for a game
    """
    if df is None or df.empty:
        return None

    games = df.to_dict("records")
    game_counter = 0

    user_stats = {"Inaccuracy": 0, "Mistake": 0, "Blunder": 0}
    opp_stats = {"Inaccuracy": 0, "Mistake": 0, "Blunder": 0}

    for game in games:
        moves = game.get("moves", [])
        if not moves:
            continue

        has_analysis = any((m.get("eval") is not None) for m in moves)
        if not has_analysis:
            continue

        game_counter += 1
        is_user_white = game.get("color") == "white"

        for i, move_data in enumerate(moves):
            is_white_move = i % 2 == 0
            is_users_move = is_user_white == is_white_move
            if move_data.get("judgment"):
                error_type = move_data.get("judgment").get("name")

                if is_users_move:
                    if error_type in user_stats:
                        user_stats[error_type] += 1
                else:
                    if error_type in opp_stats:
                        opp_stats[error_type] += 1

    results = {}
    if game_counter > 0:
        results["user_avg_inaccuracy"] = user_stats["Inaccuracy"] / game_counter
        results["user_avg_mistake"] = user_stats["Mistake"] / game_counter
        results["user_avg_blunder"] = user_stats["Blunder"] / game_counter

        results["opp_avg_inaccuracy"] = opp_stats["Inaccuracy"] / game_counter
        results["opp_avg_mistake"] = opp_stats["Mistake"] / game_counter
        results["opp_avg_blunder"] = opp_stats["Blunder"] / game_counter

        results["total_games_analyzed"] = game_counter
    else:
        return None

    return results


def _get_material_score(board, piece_values):
    """get values of pices on the board for each color"""
    w_mat = sum(
        piece_values[p.piece_type]
        for p in board.piece_map().values()
        if p.color == chess.WHITE
    )
    b_mat = sum(
        piece_values[p.piece_type]
        for p in board.piece_map().values()
        if p.color == chess.BLACK
    )
    return w_mat, b_mat


def _process_moves_for_endgame(moves, board, piece_vals, is_white):
    """process move for engame"""
    for i, m in enumerate(moves):
        try:
            board.push_san(m.get("move"))
        except ValueError:
            break

        if i < 29 or m.get("eval") is None:
            continue

        w, b = _get_material_score(board, piece_vals)
        if w <= 11 and b <= 11:
            raw = m.get("eval")
            score = (
                (100.0 if "+" in str(raw) else -100.0)
                if "Mat" in str(raw)
                else float(raw) / 100.0
            )
            return score if is_white else -score
    return None


def analyze_endgame(df):
    """
    Analyzuje úspěšnost v koncovkách rozdělenou podle objektivity pozice.
    Vrací win rate a počty odehraných her pro každou kategorii.
    """
    if df is None or df.empty:
        return None

    stats = {k: [0, 0] for k in ["total", "equal", "winning", "losing"]}
    p_vals = {
        chess.PAWN: 1,
        chess.KNIGHT: 3,
        chess.BISHOP: 3,
        chess.ROOK: 5,
        chess.QUEEN: 9,
        chess.KING: 0,
    }

    for game in df.to_dict("records"):
        moves = game.get("moves", [])
        # heuristic for not going evaluating invalid games
        if not any(m.get("eval") is not None for m in moves) or len(moves) < 30:
            continue

        res = _process_moves_for_endgame(
            moves, chess.Board(), p_vals, game.get("color") == "white"
        )

        if res is not None:
            is_win = game.get("winner") == game.get("color")

            key = "winning" if res > 1.0 else ("losing" if res < -1.0 else "equal")

            for k in ["total", key]:
                stats[k][0] += 1  # count
                if is_win:
                    stats[k][1] += 1  # wins

    results = {}
    for k, v in stats.items():
        count, wins = v
        results[f"{k}_win_rate"] = round(wins / count * 100, 1) if count > 0 else 0
        results[f"{k}_count"] = count

    return results


def analyze_time(df):
    """
    analyze clock managment
    """
    if df is None or df.empty:
        return None

    stats = {
        "ahead": {"wins": 0, "draws": 0, "losses": 0, "total": 0},
        "behind": {"wins": 0, "draws": 0, "losses": 0, "total": 0},
        "balanced": {"wins": 0, "draws": 0, "losses": 0, "total": 0},
    }

    games = df.to_dict("records")
    for game in games:
        user_color = game.get("color")
        winner = game.get("winner")
        clocks = game.get("clocks")

        if not clocks or len(clocks) < 4:
            continue

        w_clocks = np.array(clocks[0::2], dtype=float)
        b_clocks = np.array(clocks[1::2], dtype=float)

        # to be nicely paired
        min_len = min(len(w_clocks), len(b_clocks))
        w_clocks = w_clocks[:min_len]
        b_clocks = b_clocks[:min_len]

        # handle edge case dividing by zero
        w_clocks[w_clocks <= 0] = 1.0
        b_clocks[b_clocks <= 0] = 1.0

        if user_color == "white":
            ratios = w_clocks / b_clocks
        else:
            ratios = b_clocks / w_clocks

        was_ahead = np.any(ratios > 1.2)
        was_behind = np.any(ratios < (1 / 1.2))

        if winner == user_color:
            res_key = "wins"
        elif winner == "draw":
            res_key = "draws"
        else:
            res_key = "losses"

        if was_ahead:
            stats["ahead"]["total"] += 1
            stats["ahead"][res_key] += 1

        if was_behind:
            stats["behind"]["total"] += 1
            stats["behind"][res_key] += 1

        if not was_ahead and not was_behind:
            stats["balanced"]["total"] += 1
            stats["balanced"][res_key] += 1
    return stats
