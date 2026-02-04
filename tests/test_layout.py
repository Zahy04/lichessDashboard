"""
test for layout.py
"""

import sys
import os
from dash import html
from dash.development.base_component import Component

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from layout import create_layout


def test_layout_structure():
    """check basic stucture of layout"""
    layout = create_layout()
    assert isinstance(layout, html.Div)


def test_layout_contains_ids():
    """
    checks layout with correct IDs
    """
    layout = create_layout()

    found_ids = set()

    def traverse(node):
        if not isinstance(node, Component):
            return
        if hasattr(node, "id") and node.id:
            found_ids.add(node.id)

        children = getattr(node, "children", None)

        if children is None:
            return
        if isinstance(children, (list, tuple)):
            for child in children:
                traverse(child)
        else:
            traverse(children)

    traverse(layout)

    required_ids = [
        "username-input",
        "time-control-dropdown",
        "games-count-slider",
        "submit-button",
        "status-message",
        "radar-graph",
        "rating-graph",
        "win_rate-graph",
    ]

    print(f"Nalezená ID: {sorted(list(found_ids))}")

    for req_id in required_ids:
        assert req_id in found_ids, f"Chybí komponenta s ID: {req_id}"
