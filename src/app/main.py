import logging

from dash import Dash

from src.app.callbacks import register_callbacks
from src.app.layout import build_layout

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = Dash(__name__, title="Latusios Market Terminal")

server = app.server

app.layout = build_layout()

register_callbacks(app)

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=8050,
        debug=False,
    )
