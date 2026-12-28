"""The web server of St. John's Menu Map. Start reading here.

It sends the page (templates/index.html), and answers the page's questions with JSON:
  /api/places        all places on the map, without menus
  /api/menus/<id>    one menu, read live from the restaurant's website

On this computer: `uv run python app.py`. On Render, gunicorn starts `app` (see render.yaml).
"""

import logging
import os
import threading
import webbrowser

from flask import Flask, jsonify, render_template, request

from menu_map.menu_sources import MENU_SOURCES_BY_ID
from menu_map.menu_store import MenuStore
from menu_map.menu_types import MenuReadError
from menu_map.place_list import load_places

LOCAL_PORT = 5090  # Flight Price Finder already uses 5085
SECONDS_UNTIL_BROWSER_OPENS = 1

# CSP (rules for what the page may load). Food pictures come from many restaurant websites,
# so pictures may come from any https address. Everything else must be our own.
CONTENT_SECURITY_POLICY = (
    "default-src 'self'; img-src 'self' https: data:; style-src 'self' 'unsafe-inline'; "
    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
)

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
menu_store = MenuStore()
PLACES = load_places()


@app.get("/")
def show_page():
    return render_template("index.html")


@app.get("/api/places")
def list_places():
    return jsonify(PLACES)


@app.get("/api/menus/<menu_id>")
def get_menu(menu_id: str):
    source = MENU_SOURCES_BY_ID.get(menu_id)
    if source is None:
        return jsonify(error="There is no menu with this name."), 404
    wants_new = request.args.get("again") == "yes"
    try:
        return jsonify(menu_store.get_menu(source, wants_new))
    except MenuReadError as error:
        # 502 means: the website behind us failed, not we
        return jsonify(error=str(error), menuUrl=source.menu_url), 502


@app.get("/health")
def tell_health():
    """Render asks this often to see if the server runs, so it must not read any menus."""
    return "ok"


@app.after_request
def add_safety_headers(response):
    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY
    response.headers["X-Content-Type-Options"] = "nosniff"
    # OpenStreetMap refuses map pictures to pages that hide their address completely
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


if __name__ == "__main__":
    page_address = f"http://127.0.0.1:{LOCAL_PORT}/"
    if os.environ.get("OPEN_BROWSER") != "no":
        threading.Timer(SECONDS_UNTIL_BROWSER_OPENS, webbrowser.open, [page_address]).start()
    app.run(host="127.0.0.1", port=LOCAL_PORT, threaded=True)
