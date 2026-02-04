#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @generated [partially] Gemini 2025-12-1: prompt: vytvor zakladni dash layout
"""creates layout for the html"""

from dash import dcc, html


def create_layout():
    "creates layout for the html"
    return html.Div(
        style={
            "fontFamily": "Arial, sans-serif",
            "maxWidth": "1200px",
            "margin": "0 auto",
            "padding": "20px",
        },
        children=[
            html.H1("♟️ Lichess Report účtu", style={"textAlign": "center"}),
            html.Div(
                style={
                    "backgroundColor": "#f9f9f9",
                    "padding": "20px",
                    "borderRadius": "10px",
                    "boxShadow": "0 2px 5px rgba(0,0,0,0.1)",
                },
                children=[
                    html.Label("Uživatelské jméno:"),
                    dcc.Input(
                        id="username-input",
                        value="Zahy13",
                        type="text",
                        style={
                            "width": "100%",
                            "padding": "8px",
                            "marginBottom": "10px",
                        },
                    ),
                    html.Label("Typ hry (Time Control):"),
                    dcc.Dropdown(
                        id="time-control-dropdown",
                        options=[
                            {"label": "Blitz", "value": "blitz"},
                            {"label": "Rapid", "value": "rapid"},
                            {"label": "Bullet", "value": "bullet"},
                            {"label": "Classical", "value": "classical"},
                        ],
                        value="blitz",
                        clearable=False,
                        style={"marginBottom": "10px"},
                    ),
                    html.Label("Počet her ke stažení:"),
                    dcc.Slider(
                        id="games-count-slider",
                        min=10,
                        max=100,
                        step=10,
                        value=30,
                        marks={i: str(i) for i in range(10, 101, 10)},
                    ),
                    html.Br(),
                    html.Div(
                        style={
                            "display": "flex",
                            "alignItems": "center",
                            "gap": "15px",
                            "marginTop": "15px",
                        },
                        children=[
                            html.Button(
                                "Načíst a Vizualizovat",
                                id="submit-button",
                                n_clicks=0,
                                style={
                                    "backgroundColor": "#007bff",
                                    "color": "white",
                                    "padding": "10px 20px",
                                    "border": "none",
                                    "borderRadius": "5px",
                                    "cursor": "pointer",
                                    "fontSize": "16px",
                                },
                            ),
                            dcc.Loading(
                                id="loading-spinner",
                                type="dot",
                                color="#007bff",
                                children=html.Div(
                                    id="status-message",
                                    style={"fontWeight": "bold", "color": "#333"},
                                ),
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                style={"marginTop": "30px"},
                children=[
                    html.H3("Shrnutí"),
                    dcc.Graph(id="radar-graph"),
                    html.H3("1. Vývoj Ratingu"),
                    dcc.Graph(id="rating-graph"),
                    html.H3("2. Win-rate sloupcový graf"),
                    dcc.Graph(id="win_rate-graph"),
                    html.H3("3. Opening po 15 tazích"),
                    dcc.Graph(id="opening-graph"),
                    html.H3("4. Advantage capitalization"),
                    dcc.Graph(id="capitalization-graph"),
                    html.H3("5. Resourcefulness"),
                    dcc.Graph(id="resourcefulness-graph"),
                    html.H3("6. Tactics"),
                    dcc.Graph(id="tactics-graph"),
                    html.H3("7. Endgame"),
                    dcc.Graph(id="endgame-graph"),
                    html.H3("8. Time managment"),
                    dcc.Graph(id="time_managment-graph"),
                ],
            ),
        ],
    )
