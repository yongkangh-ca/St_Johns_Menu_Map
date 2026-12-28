"""All places on the map: places.json, joined with the menus from menu_sources.py.

places.json is made by tools/update_places.py. Do not edit it by hand.
"""

import json
import re
import unicodedata
from pathlib import Path

from menu_map.menu_sources import MENU_SOURCES, MenuSource

PLACES_FILE = Path(__file__).parent / "places.json"


def simplify_name(name: str) -> str:
    """Keep only letters and digits, so "Ches' Fish & Chips" and "CHES FISH CHIPS" are the same."""
    without_accents = unicodedata.normalize("NFD", name)
    return re.sub(r"[^a-z0-9]", "", without_accents.lower())


def load_places() -> list[dict]:
    """Every place gets "menuId", which is empty when we have no menu for it."""
    places = json.loads(PLACES_FILE.read_text(encoding="utf-8"))
    for place in places:
        source = _find_menu_source(place)
        place["menuId"] = source.id if source else ""
    return places


def _find_menu_source(place: dict) -> MenuSource | None:
    place_name = simplify_name(place["name"])
    for source in MENU_SOURCES:
        has_name = place_name in {simplify_name(name) for name in source.place_names}
        if has_name and source.address_part in place["address"]:
            return source
    return None
