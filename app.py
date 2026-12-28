"""The web server of St. John's Menu Map. Start reading here.

It sends the page (templates/index.html), and answers the page's questions with JSON:
  /api/restaurants              all restaurants, without menus
  /api/restaurants/<id>/menu    one menu, read live from the restaurant's website

On this computer: `uv run python app.py`. On Render, gunicorn starts `app` (see render.yaml).
"""

import logging
import os
import threading
import webbrowser

from flask import Flask, jsonify, render_template, request

from menu_map.menu_store import MenuStore
from menu_map.menu_types import MenuReadError
from menu_map.restaurants import RESTAURANTS, RESTAURANTS_BY_ID, Restaurant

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


@app.get("/")
def show_page():
    return render_template("index.html")


@app.get("/api/restaurants")
def list_restaurants():
    return jsonify([_describe_restaurant(restaurant) for restaurant in RESTAURANTS])


@app.get("/api/restaurants/<restaurant_id>/menu")
def get_menu(restaurant_id: str):
    restaurant = RESTAURANTS_BY_ID.get(restaurant_id)
    if restaurant is None:
        return jsonify(error="There is no restaurant with this name."), 404
    wants_new = request.args.get("again") == "yes"
    try:
        return jsonify(menu_store.get_menu(restaurant, wants_new))
    except MenuReadError as error:
        # 502 means: the website behind us failed, not we
        return jsonify(error=str(error)), 502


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


def _describe_restaurant(restaurant: Restaurant) -> dict:
    return {
        "id": restaurant.id,
        "name": restaurant.name,
        "kindOfFood": restaurant.kind_of_food,
        "address": restaurant.address,
        "latitude": restaurant.latitude,
        "longitude": restaurant.longitude,
        "website": restaurant.website,
        "menuUrl": restaurant.menu_url,
        "note": restaurant.note,
    }


if __name__ == "__main__":
    page_address = f"http://127.0.0.1:{LOCAL_PORT}/"
    if os.environ.get("OPEN_BROWSER") != "no":
        threading.Timer(SECONDS_UNTIL_BROWSER_OPENS, webbrowser.open, [page_address]).start()
    app.run(host="127.0.0.1", port=LOCAL_PORT, threaded=True)
