# @generated [partially] Gemini 2025-12-20: prompt:
# refactoring kodu, odstraneni duplicit a oprava Pylint chyb
"""
module for making graphs
"""
import plotly.graph_objects as go
from quotes import (
    opening_summary,
    capitalization_summary,
    resourcefulness_summary,
    endgame_summary,
    winrate_summary,
    time_summary,
    radar_summary,
    tactics_summary,
)

COLORS = {
    "win": "#2ecc71",
    "draw": "#95a5a6",
    "loss": "#e74c3c",
    "white": "#bdc3c7",
    "black": "#2c3e50",
    "primary": "#3498db",
    "highlight": "#007bff",
}


def _get_base_layout(height=500, title=None, **kwargs):
    """creates basic layout for the majority of the graphs"""
    layout = {
        "height": height,
        "margin": {"l": 20, "r": 20, "t": 60, "b": 20},
        "plot_bgcolor": "white",
        "title": title,
        **kwargs,
    }
    return layout


def _add_summary(fig, text, title=None, y_pos=1.0):
    """creates standardized summary text to the graph"""
    if title:
        fig.add_annotation(
            x=0.55,
            y=1.0,
            xref="paper",
            yref="paper",
            text=f"<b>{title}</b>",
            showarrow=False,
            font={"size": 22, "color": "black"},
            xanchor="left",
            yanchor="top",
        )

    fig.add_annotation(
        x=0.55,
        y=y_pos,
        xref="paper",
        yref="paper",
        text=text,
        showarrow=False,
        font={"size": 15, "color": "black"},
        xanchor="left",
        yanchor="top",
        align="left",
        width=500,
        borderpad=10,
    )


def _empty_graph(text="Žádná data"):
    """empty graph with messeage"""
    fig = go.Figure()
    fig.update_layout(title=text, xaxis={"visible": False}, yaxis={"visible": False})
    return fig


def rating_graph(u_dates, time_control):
    """makes graph of a rating change"""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=u_dates["date"],
            y=u_dates["rating"],
            mode="lines+markers",
            name="Rating",
            line={"color": COLORS["primary"], "width": 3},
            marker={"size": 6},
            hovertemplate="Rating: %{y}<br>%{text}<extra></extra>",
        )
    )
    fig.update_layout(
        title=f"Vývoj Ratingu ({time_control})",
        margin={"l": 40, "r": 40, "t": 40, "b": 40},
    )
    return fig


def winrate_graph(win_rates):
    """makes winrate graph"""
    categories = ["Všechny hry", "Za bílého", "Za černého"]

    # Data structure: (Name, DataKeySuffix, Color)
    traces_config = [
        ("Výhra", "_win_rate", COLORS["win"]),
        ("Remíza", "_draw_rate", COLORS["draw"]),
        ("Prohra", "_lost_rate", COLORS["loss"]),
    ]

    fig = go.Figure()

    for name, suffix, color in traces_config:
        y_vals = [
            win_rates[f"all{suffix}"] * 100,
            win_rates[f"white{suffix}"] * 100,
            win_rates[f"black{suffix}"] * 100,
        ]
        fig.add_trace(
            go.Bar(
                name=name,
                x=categories,
                y=y_vals,
                marker_color=color,
                texttemplate="%{y:.1f}%",
                textposition="auto",
                textangle=0,
            )
        )

    fig.update_layout(
        _get_base_layout(
            barmode="group",
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "left",
                "x": 0,
            },
            xaxis={"domain": [0, 0.45], "anchor": "y"},
            yaxis={
                "title": "Procenta (%)",
                "range": [0, 100],
                "domain": [0, 1],
                "anchor": "x",
            },
        )
    )

    _add_summary(fig, winrate_summary(win_rates), y_pos=1.0)
    return fig


def capitalization_graph(username, cap_dict, benchmarks, group):
    """makes capitalization graph"""
    thresholds = ["1.5+", "2+", "3+", "4+"]

    user_values = []
    for t in thresholds:
        total = cap_dict.get(f"games with {t}", 0)
        won = cap_dict.get(f"games won with {t}", 0)
        user_values.append((won / total * 100) if total > 0 else 0)

    colors_user = ["#b8e0d4", "#95d1c0", "#72c2ac", "#4faf98"]
    colors_dummy = ["#f0f0f0"] * 4

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=thresholds,
            y=user_values,
            name=username,
            marker_color=colors_user,
            text=[f"{round(v)}%" for v in user_values],
            textposition="outside",
            textfont={"weight": "bold"},
            xaxis="x",
            yaxis="y",
        )
    )

    fig.add_trace(
        go.Bar(
            x=thresholds,
            y=benchmarks,
            name="Ostatní",
            marker_color=colors_dummy,
            text=[f"{v}%" for v in benchmarks],
            textposition="outside",
            xaxis="x2",
            yaxis="y",
        )
    )

    summary = capitalization_summary(
        cap_dict["games with 4+"], cap_dict["games won with 4+"], benchmarks[3]
    )

    _add_summary(fig, summary, title="Advantage Capitalization", y_pos=0.85)

    fig.update_layout(
        _get_base_layout(
            height=600,
            showlegend=False,
            xaxis={
                "domain": [0, 0.25],
                "title": f"<b>{username}</b>",
                "anchor": "y",
                "showgrid": False,
            },
            xaxis2={
                "domain": [0.28, 0.53],
                "title": group,
                "anchor": "y",
                "showgrid": False,
            },
            yaxis={
                "domain": [0, 1],
                "range": [0, 115],
                "showgrid": True,
                "gridcolor": "#eee",
            },
        )
    )
    return fig


def resourcefulness_graph(username, res_dict, benchmarks, group):
    """makes resourcefulness graph"""
    thresholds = ["-1.5", "-2", "-3", "-4"]
    user_values = []

    for t in thresholds:
        clean_t = t.replace("with ", "").strip()
        total = res_dict.get(f"games with {clean_t}", 0)
        saved = res_dict.get(
            f"games not lost with {clean_t}",
            res_dict.get(f"games not lost {clean_t}", 0),
        )
        user_values.append((saved / total * 100) if total != 0 else 0)

    colors_user = ["#ffccbc", "#ffab91", "#ff7043", "#d84315"]

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=thresholds,
            y=user_values,
            name=username,
            marker_color=colors_user,
            text=[f"{round(v)}%" for v in user_values],
            textposition="outside",
            textfont={"weight": "bold"},
            xaxis="x",
            yaxis="y",
        )
    )

    fig.add_trace(
        go.Bar(
            x=thresholds,
            y=benchmarks,
            name="Ostatní",
            marker_color=["#f0f0f0"] * 4,
            text=[f"{v}%" for v in benchmarks],
            textposition="outside",
            xaxis="x2",
            yaxis="y",
        )
    )

    summary = resourcefulness_summary(
        res_dict["games with -1.5"], res_dict["games not lost with -1.5"], benchmarks[0]
    )

    _add_summary(fig, summary, title="Resourcefulness", y_pos=0.85)

    fig.update_layout(
        _get_base_layout(
            height=600,
            showlegend=False,
            xaxis={
                "domain": [0, 0.25],
                "title": f"<b>{username}</b>",
                "anchor": "y",
                "showgrid": False,
            },
            xaxis2={
                "domain": [0.28, 0.53],
                "title": group,
                "anchor": "y",
                "showgrid": False,
            },
            yaxis={
                "domain": [0, 1],
                "range": [0, 115],
                "showgrid": True,
                "gridcolor": "#eee",
                "title": "% zachráněných",
            },
        )
    )
    return fig


def tactics_graph(tactics, tac_benchmarks, group_name):
    """makes tactics graph"""
    if not tactics:
        return _empty_graph("Žádná data pro taktiku")

    categories = ["Ty", "Soupeři", f"Skupina\n({group_name})"]

    u_vals = [
        tactics.get(f"user_avg_{k}", 0) for k in ["inaccuracy", "mistake", "blunder"]
    ]
    o_vals = [
        tactics.get(f"opp_avg_{k}", 0) for k in ["inaccuracy", "mistake", "blunder"]
    ]

    y_data = list(
        zip(u_vals, o_vals, tac_benchmarks if tac_benchmarks else [2.8, 1.9, 2.4])
    )

    traces_conf = [
        ("Hrubky", y_data[2], "#cf3902"),
        ("Chyby", y_data[1], "#e67e22"),
        ("Nepřesnosti", y_data[0], "#faeb20"),
    ]

    fig = go.Figure()
    totals = [sum(x) for x in zip(*y_data)]

    for name, data, color in traces_conf:
        fig.add_trace(
            go.Bar(
                name=name,
                x=categories,
                y=data,
                marker_color=color,
                text=data,
                texttemplate="%{y:.1f}",
                textposition="auto",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=categories,
            y=totals,
            text=[f"Celkem: {t:.1f}" for t in totals],
            mode="text",
            textposition="top center",
            textfont={"size": 12, "color": "black", "weight": "bold"},
            showlegend=False,
            hoverinfo="skip",
        )
    )

    summary = tactics_summary(tactics, tac_benchmarks, group_name)
    _add_summary(fig, summary, title="Tactical Precision", y_pos=0.85)

    max_val = max(totals) if totals else 5

    fig.update_layout(
        _get_base_layout(
            height=600,
            barmode="stack",
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "left",
                "x": 0,
            },
            xaxis={"domain": [0, 0.55], "showgrid": False},
            yaxis={
                "domain": [0, 1],
                "range": [0, max_val * 1.2],
                "title": "Průměrný počet chyb",
                "showgrid": True,
                "gridcolor": "#eee",
            },
        )
    )
    return fig


def endgame_graph(endgame_stats):
    """makes endgame graph"""
    if not endgame_stats:
        return _empty_graph()

    categories = ["V nevýhodě", "Vyrovnané", "Ve výhodě", "Celkově"]
    keys = ["losing", "equal", "winning", "total"]

    values = [endgame_stats.get(f"{k}_win_rate", 0) for k in keys]
    counts = [endgame_stats.get(f"{k}_count", 0) for k in keys]
    y_labels = [f"{cat} ({cnt})" for cat, cnt in zip(categories, counts)]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=y_labels,
            x=values,
            orientation="h",
            marker_color="#FF9900",
            text=values,
            texttemplate="%{x:.1f}%",
            textposition="outside",
            name="Endgame Winrate",
        )
    )

    fig.add_annotation(
        x=0.225,
        y=1.05,
        xref="paper",
        yref="paper",
        text="<b>Úspěšnost v koncovkách</b>",
        showarrow=False,
        font={"size": 18},
        xanchor="center",
    )

    _add_summary(fig, endgame_summary(endgame_stats), y_pos=1.0)

    fig.update_layout(
        _get_base_layout(
            height=600,
            showlegend=False,
            xaxis={
                "domain": [0, 0.45],
                "range": [0, 115],
                "title": "Win Rate (%)",
                "showgrid": True,
                "gridcolor": "#eee",
            },
            yaxis={"domain": [0, 1], "type": "category"},
        )
    )
    return fig


def opening_graph(evals, white_df, black_df):
    """makes opening graph"""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=["Celkově", "Za bílého", "Za černého"],
            y=[evals["all_eval"], evals["white_eval"], evals["black_eval"]],
            marker_color=[COLORS["primary"], COLORS["white"], COLORS["black"]],
            texttemplate="%{y:.2f}",
            textposition="outside",
            xaxis="x",
            yaxis="y",
            name="Souhrn",
        )
    )

    for _, (df, color, name, ax_idx) in enumerate(
        [
            (white_df, COLORS["white"], "Bílý Top 5", 2),
            (black_df, COLORS["black"], "Černý Top 5", 3),
        ]
    ):
        if df.empty:
            continue
        y_lbls = [f"{idx} ({row['games_count']})" for idx, row in df.iterrows()]
        fig.add_trace(
            go.Bar(
                y=y_lbls,
                x=df["eval"],
                orientation="h",
                marker_color=color,
                text=df["eval"],
                texttemplate="%{x:.2f}",
                textposition="outside",
                xaxis=f"x{ax_idx}",
                yaxis=f"y{ax_idx}",
                name=name,
            )
        )

    range_size = max(2, abs(evals["all_eval"]) + 1)
    mv_w = max((white_df["eval"].abs().max() if not white_df.empty else 0) + 2, 3)
    mv_b = max((black_df["eval"].abs().max() if not black_df.empty else 0) + 2, 3)

    summary = opening_summary(evals, white_df, black_df)
    _add_summary(fig, summary, y_pos=1.0)

    for txt, y_p in [
        ("Průměrná výhoda", 1.02),
        ("Top 5 Bílý", 0.66),
        ("Top 5 Černý", 0.30),
    ]:
        fig.add_annotation(
            x=0.225,
            y=y_p,
            xref="paper",
            yref="paper",
            text=f"<b>{txt}</b>",
            showarrow=False,
            font={"size": 14},
            xanchor="center",
        )

    fig.update_layout(
        _get_base_layout(
            height=1600,
            showlegend=False,
            xaxis={"domain": [0, 0.45], "anchor": "y"},
            yaxis={
                "domain": [0.70, 1],
                "title": "points",
                "range": [-range_size, range_size],
            },
            xaxis2={
                "domain": [0, 0.45],
                "range": [-mv_w, mv_w],
                "title": "Eval (Bílý)",
                "anchor": "y2",
            },
            yaxis2={"domain": [0.36, 0.64], "anchor": "x2", "autorange": "reversed"},
            xaxis3={
                "domain": [0, 0.45],
                "range": [-mv_b, mv_b],
                "title": "Eval (Černý)",
                "anchor": "y3",
            },
            yaxis3={"domain": [0, 0.28], "anchor": "x3", "autorange": "reversed"},
        )
    )
    return fig


def time_management_graph(time_stats):
    """makes time managment graph"""
    if not time_stats:
        return _empty_graph("Žádná data pro čas")

    cats = ["behind", "balanced", "ahead"]
    labels = ["Méně času", "Vyrovnané", "Více času"]

    wins, draws, losses, totals = [], [], [], []
    for k in cats:
        d = time_stats.get(k, {"wins": 0, "draws": 0, "losses": 0, "total": 0})
        wins.append(d["wins"])
        draws.append(d["draws"])
        losses.append(d["losses"])
        totals.append(d["total"])

    y_labels = [f"{l} ({t})" for l, t in zip(labels, totals)]

    fig = go.Figure()
    for name, data, color in [
        ("Výhry", wins, COLORS["win"]),
        ("Remízy", draws, COLORS["draw"]),
        ("Prohry", losses, COLORS["loss"]),
    ]:
        fig.add_trace(
            go.Bar(
                name=name,
                y=y_labels,
                x=data,
                orientation="h",
                marker_color=color,
                text=data,
                textposition="auto",
                hoverinfo="x+name",
            )
        )

    _add_summary(fig, time_summary(time_stats), y_pos=1.0)

    max_x = max(totals) if totals else 10
    fig.update_layout(
        _get_base_layout(
            barmode="stack",
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "left",
                "x": 0,
            },
            xaxis={
                "domain": [0, 0.45],
                "range": [0, max_x * 1.15],
                "title": "Počet her",
                "showgrid": True,
                "gridcolor": "#eee",
            },
            yaxis={"domain": [0, 1], "type": "category"},
        )
    )
    return fig


def _calculate_radar_values(stats_pkg):
    """helper function for caluclation the pards of radar graph"""
    values = []

    # 1. Time Management
    t_data = stats_pkg.get("time") or {}

    def _ts(cat):
        d = t_data.get(cat, {})
        tot = d.get("total", 0)
        return (
            ((d.get("wins", 0) + 0.5 * d.get("draws", 0)) / tot * 100)
            if tot > 0
            else 50
        )

    values.append((_ts("ahead") + _ts("balanced")) / 2)

    # 2. Tactics
    tact = stats_pkg.get("tactics")
    if tact and "user_avg_inaccuracy" in tact:
        pen = (
            1 * tact["user_avg_inaccuracy"]
            + 5 * tact["user_avg_mistake"]
            + 10 * tact["user_avg_blunder"]
        )
        values.append(max(0, min(100, 100 - pen)))
    else:
        values.append(50)

    # 3. Endgame & 4. Opening
    values.append(stats_pkg.get("endgame", {}).get("total_win_rate", 0))
    values.append(
        max(
            0, min(100, (stats_pkg.get("opening", {}).get("all_eval", 0) + 2) / 4 * 100)
        )
    )

    # 5. Cap & 6. Res
    for idx, key in [(4, "games with 2+"), (5, "games with -2")]:
        st = stats_pkg.get("cap_stats" if idx == 4 else "res_stats", {})
        total = st.get(key, 0)
        label = key.split()[-1]
        won_key = (
            f"games won with {label}" if idx == 4 else f"games not lost with {label}"
        )
        values.append((st.get(won_key, 0) / total * 100) if total > 0 else 50)

    return values


def radar_graph(all_stats):
    """
    creates redar graph with six metrics
    """
    categories = [
        "Time Management",
        "Tactics",
        "Endgame",
        "Opening",
        "Capitalization",
        "Resourcefulness",
    ]

    raw_values = _calculate_radar_values(all_stats)

    plot_values = raw_values + [raw_values[0]]
    plot_categories = categories + [categories[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=[round(v, 1) for v in plot_values],
            theta=plot_categories,
            fill="toself",
            mode="lines+markers+text",
            text=[round(v, 1) for v in plot_values],
            textposition="top center",
            textfont={
                "size": 12,
                "color": COLORS["highlight"],
                "family": "Arial Black",
            },
            line_color=COLORS["highlight"],
        )
    )

    _add_summary(fig, radar_summary(plot_values, categories), y_pos=1.0)

    fig.update_layout(
        height=500,
        margin={"l": 20, "r": 20, "t": 60, "b": 20},
        polar={
            "domain": {"x": [0, 0.45]},
            "radialaxis": {
                "range": [0, 110],
                "showticklabels": False,
                "showline": False,
                "gridcolor": "#eee",
            },
            "angularaxis": {"gridcolor": "#eee", "showline": False},
            "bgcolor": "white",
        },
        showlegend=False,
    )
    return fig
