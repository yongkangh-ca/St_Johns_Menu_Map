"""Downloads all places to eat and drink from OpenStreetMap into menu_map/places.json.

    uv run python tools/update_places.py

Run it every few months: restaurants open and close. Look at the changes before you commit them.
"""

import json
import math
import re
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))

from menu_map.place_list import simplify_name  # noqa: E402
from tools.place_fixes import (  # noqa: E402
    BETTER_WEBSITES,
    EXTRA_PLACES,
    REMOVED_PLACES,
    WRONG_WEBSITES,
)

PLACES_FILE = Path(__file__).parent.parent / "menu_map" / "places.json"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
TIMEOUT_SECONDS = 90
# South, west, north, east: St. John's, Mount Pearl, Paradise, Torbay and Petty Harbour
AREA = "47.46,-52.90,47.66,-52.61"
SAME_PLACE_METRES = 60
METRES_PER_DEGREE = 111_320

QUERY = f"""
[out:json][timeout:60];
(
  nwr["amenity"~"^(restaurant|cafe|fast_food|pub|bar|ice_cream|food_court|biergarten)$"]["name"]({AREA});
  nwr["shop"~"^(bakery|deli|pastry|coffee|tea|confectionery)$"]["name"]({AREA});
  nwr["craft"~"^(brewery|distillery)$"]["name"]({AREA});
);
out center tags;
"""

GROUP_BY_KIND = {
    "restaurant": "restaurant",
    "deli": "restaurant",
    "fast_food": "fast-food",
    "food_court": "fast-food",
    "cafe": "cafe",
    "coffee": "cafe",
    "tea": "cafe",
    "bakery": "sweets",
    "pastry": "sweets",
    "confectionery": "sweets",
    "ice_cream": "sweets",
    "pub": "bar",
    "bar": "bar",
    "biergarten": "bar",
    "brewery": "bar",
    "distillery": "bar",
}


def download_places() -> list[dict]:
    response = requests.post(
        OVERPASS_URL,
        data={"data": QUERY},
        headers={"User-Agent": "StJohnsMenuMap/1.0"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["elements"]


def describe_place(element: dict) -> dict:
    tags = element["tags"]
    # Buildings have their position in "center"
    position = element.get("center", element)
    kind = tags.get("amenity") or tags.get("shop") or tags.get("craft")
    if kind not in GROUP_BY_KIND:
        kind = tags.get("shop") or tags.get("craft")
    name = tags["name"].strip()
    town = tags.get("addr:city", "")
    street_address = f"{tags.get('addr:housenumber', '')} {tags.get('addr:street', '')}".strip()
    is_other_town = bool(town) and "john" not in town.lower()
    return {
        "name": name,
        "group": GROUP_BY_KIND[kind],
        "cuisines": [part.strip() for part in tags.get("cuisine", "").split(";") if part.strip()],
        "latitude": round(position["lat"], 5),
        "longitude": round(position["lon"], 5),
        "address": ", ".join(filter(None, [street_address, town if is_other_town else ""])),
        "phone": tags.get("phone") or tags.get("contact:phone", ""),
        "openingHours": tags.get("opening_hours", ""),
        "website": find_website(name, tags),
        "isChain": "brand:wikidata" in tags,
    }


def find_website(name: str, tags: dict) -> str:
    if name in BETTER_WEBSITES:
        return BETTER_WEBSITES[name]
    website = tags.get("website") or tags.get("contact:website") or tags.get("contact:facebook", "")
    is_usable = website.startswith(("http://", "https://")) and website not in WRONG_WEBSITES
    return website if is_usable else ""


def remove_doubles(places: list[dict]) -> list[dict]:
    """The map sometimes has a place twice: once as a point, once as a building."""
    kept_places: list[dict] = []
    # The place with the most facts comes first, so that one is kept
    for place in sorted(places, key=lambda place: -sum(bool(value) for value in place.values())):
        if not any(is_same_place(place, kept) for kept in kept_places):
            kept_places.append(place)
    return kept_places


def is_same_place(one: dict, other: dict) -> bool:
    metres_north = (one["latitude"] - other["latitude"]) * METRES_PER_DEGREE
    degree_width = METRES_PER_DEGREE * math.cos(math.radians(one["latitude"]))
    metres_east = (one["longitude"] - other["longitude"]) * degree_width
    is_near = math.hypot(metres_north, metres_east) < SAME_PLACE_METRES
    return is_near and simplify_name(one["name"]) == simplify_name(other["name"])


def add_ids(places: list[dict]) -> list[dict]:
    """Give each place a short id for the page address. Branches get a number."""
    used_ids: set[str] = set()
    places_with_ids = []
    for place in sorted(places, key=lambda place: (place["name"].lower(), place["latitude"])):
        base_id = re.sub(r"[^a-z0-9]+", "-", place["name"].lower().replace("'", "")).strip("-")
        place_id, number = base_id, 1
        while place_id in used_ids:
            number += 1
            place_id = f"{base_id}-{number}"
        used_ids.add(place_id)
        places_with_ids.append({"id": place_id, **place})
    return places_with_ids


def main() -> None:
    elements = [e for e in download_places() if e["tags"]["name"] not in REMOVED_PLACES]
    places = [describe_place(element) for element in elements + EXTRA_PLACES]
    places = add_ids(remove_doubles(places))
    # One place on each line, so Git shows clearly which places changed
    lines = ",\n".join(json.dumps(place, ensure_ascii=True) for place in places)
    PLACES_FILE.write_text(f"[\n{lines}\n]\n", encoding="utf-8", newline="\n")
    print(f"Saved {len(places)} places in {PLACES_FILE} ({len(elements)} came from OpenStreetMap).")


if __name__ == "__main__":
    main()
