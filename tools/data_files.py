"""Knows where the data of the website is, and reads and writes it. site/data/README.md explains the files."""

import json
from pathlib import Path

DATA_FOLDER = Path(__file__).parent.parent / "site" / "data"
MAP_FILE = DATA_FOLDER / "map" / "map.json"
PLACES_FILE = DATA_FOLDER / "restaurants" / "places.json"
CATEGORIES_FILE = DATA_FOLDER / "restaurants" / "categories.json"


def read_map_settings() -> dict:
    return json.loads(MAP_FILE.read_text(encoding="utf-8"))


def read_places() -> list[dict]:
    return json.loads(PLACES_FILE.read_text(encoding="utf-8"))


def read_categories() -> dict:
    return json.loads(CATEGORIES_FILE.read_text(encoding="utf-8"))


def save_places(places: list[dict]) -> None:
    # One place on each line, so Git shows clearly which places changed
    lines = ",\n".join(json.dumps(place, ensure_ascii=True) for place in places)
    PLACES_FILE.write_text(f"[\n{lines}\n]\n", encoding="utf-8", newline="\n")
