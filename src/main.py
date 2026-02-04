"""main.py runs the server"""

import dash
from layout import create_layout
from callbacks import register_callbacks

app = dash.Dash(__name__)
app.title = "Lichess Vizualizace"

app.layout = create_layout()

register_callbacks(app)


if __name__ == "__main__":
    app.run(debug=False)
