"""Downloads all places to eat and drink into site/data/restaurants/places.json, from OpenStreetMap and Overture Maps.

    uv run python tools/update_places.py

Run it every few months: restaurants open and close. Look at the changes before you commit them.
"""

import re
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.data_files import PLACES_FILE, read_categories, read_map_settings, save_places  # noqa: E402
from tools.describe_place import describe_place, write_street_address  # noqa: E402
from tools.distance import measure_distance  # noqa: E402
from tools.find_chains import add_chain_names  # noqa: E402
from tools.merge_places import is_social_page, merge_places, split_into_words  # noqa: E402
from tools.nearest_street import add_missing_streets  # noqa: E402
from tools.overture_places import download_overture_places  # noqa: E402
from tools.place_fixes import CHAIN_WEBSITES, EXTRA_PLACES, REMOVED_PLACES  # noqa: E402

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
TIMEOUT_SECONDS = 90
# South, west, north, east: St. John's, Mount Pearl, Paradise, Torbay and Petty Harbour
AREA = ",".join(str(read_map_settings()["placesArea"][side]) for side in ("south", "west", "north", "east"))
SAME_PLACE_METRES = 60

PLACES_QUERY = f"""
[out:json][timeout:60];
(
  nwr["amenity"~"^(restaurant|cafe|fast_food|pub|bar|ice_cream|food_court|biergarten)$"]["name"]({AREA});
  nwr["shop"~"^(bakery|deli|pastry|coffee|tea|confectionery)$"]["name"]({AREA});
  nwr["craft"~"^(brewery|distillery)$"]["name"]({AREA});
);
out center tags;
"""

# The named streets, for places without an address
STREET_QUERY = f"""
[out:json][timeout:60];
way["highway"~"^(trunk|primary|secondary|tertiary|unclassified|residential|living_street|pedestrian)$"]["name"]({AREA});
out tags geom;
"""


def ask_openstreetmap(query: str) -> list[dict]:
    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": "StJohnsMenuMap/1.0"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["elements"]


def is_removed(element: dict) -> bool:
    name = element["tags"]["name"].strip()
    return name in REMOVED_PLACES or f"{name}, {write_street_address(element['tags'])}" in REMOVED_PLACES


def describe_overture_places() -> list[dict]:
    return [
        {**describe_place(element), "confidence": element["confidence"]}
        for element in download_overture_places(AREA)
        if not is_removed(element)
    ]


def remove_doubles(places: list[dict]) -> list[dict]:
    """OpenStreetMap sometimes has a place twice: once as a point, once as a building."""
    kept_places: list[dict] = []
    # The place with the most facts comes first, so that one is kept
    for place in sorted(places, key=lambda place: -sum(bool(value) for value in place.values())):
        same_places = [kept for kept in kept_places if is_double(place, kept)]
        if not same_places:
            kept_places.append(place)
    return kept_places


def is_double(one: dict, other: dict) -> bool:
    is_near = measure_distance(one, other) < SAME_PLACE_METRES
    return is_near and "".join(split_into_words(one["name"])) == "".join(split_into_words(other["name"]))


def add_chain_websites(places: list[dict]) -> None:
    """Branches often have no website of their own in the data, but the chain has one."""
    for place in places:
        words = split_into_words(place["name"])
        for chain_name, website in CHAIN_WEBSITES.items():
            chain_words = split_into_words(chain_name)
            if words[: len(chain_words)] == chain_words and (not place["website"] or is_social_page(place["website"])):
                place["website"] = website


def add_food_categories(places: list[dict]) -> None:
    """The checkbox "Pizza and Italian" has the tags "pizza" and "italian", for example."""
    food_categories = read_categories()["foodCategories"]
    for place in places:
        place["foodCategories"] = [
            category["id"] for category in food_categories if set(category["tags"]) & set(place["tags"])
        ]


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
    elements = [e for e in ask_openstreetmap(PLACES_QUERY) if not is_removed(e)]
    own_places = remove_doubles([describe_place(element) for element in elements + EXTRA_PLACES])
    places = add_ids(merge_places(own_places, describe_overture_places()))
    add_chain_websites(places)
    add_missing_streets(places, ask_openstreetmap(STREET_QUERY))
    add_food_categories(places)
    add_chain_names(places)
    save_places(places)
    print(f"Saved {len(places)} places in {PLACES_FILE} ({len(own_places)} came from OpenStreetMap).")


if __name__ == "__main__":
    main()
