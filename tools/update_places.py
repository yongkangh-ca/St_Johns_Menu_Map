"""Downloads all places to eat and drink from OpenStreetMap into site/places.json.

    uv run python tools/update_places.py

Run it every few months: restaurants open and close. Look at the changes before you commit them.
"""

import json
import math
import re
import sys
import unicodedata
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.place_fixes import (  # noqa: E402
    BETTER_WEBSITES,
    EXTRA_PLACES,
    MISSING_CUISINES,
    REMOVED_PLACES,
    WRONG_WEBSITES,
)

PLACES_FILE = Path(__file__).parent.parent / "site" / "places.json"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
TIMEOUT_SECONDS = 90
# South, west, north, east: St. John's, Mount Pearl, Paradise, Torbay and Petty Harbour
AREA = "47.46,-52.90,47.66,-52.61"
SAME_PLACE_METRES = 60
METRES_PER_DEGREE = 111_320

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

# What a visitor reads, when it is not simply the word from OpenStreetMap
NAME_BY_KIND = {
    "fast_food": "Fast food", "food_court": "Food court", "ice_cream": "Ice cream shop", "deli": "Deli",
    "coffee": "Coffee shop", "tea": "Tea shop", "pastry": "Pastry shop", "confectionery": "Sweet shop",
    "biergarten": "Beer garden",
}
# Only for words that do not explain themselves. Others get their "_" replaced by a space.
FOOD_BY_CUISINE = {
    "coffee_shop": "coffee", "burger": "burgers", "sandwich": "sandwiches", "pancake": "pancakes",
    "donut": "donuts", "hot_dog": "hot dogs", "salad": "salads", "juice": "juices", "steak_house": "steaks",
    "italian_pizza": "pizza", "regional": "local food", "bar_and_grill": "grilled food", "noodle": "noodles",
    "wings": "chicken wings",
}
NATIONAL_CUISINES = {
    "american", "asian", "canadian", "caribbean", "chinese", "filipino", "greek", "indian", "italian", "japanese",
    "korean", "lebanese", "mediterranean", "mexican", "pakistani", "tex-mex", "thai", "vietnamese",
}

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


def ask_openstreetmap(query: str) -> list[dict]:
    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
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
    cuisines = tags.get("cuisine") or MISSING_CUISINES.get(name, "")
    cuisines = [part.strip().lower() for part in cuisines.split(";") if part.strip()]
    return {
        "name": name,
        "description": write_description(kind, cuisines),
        "group": GROUP_BY_KIND[kind],
        "cuisines": cuisines,
        "latitude": round(position["lat"], 5),
        "longitude": round(position["lon"], 5),
        "address": ", ".join(filter(None, [street_address, town if is_other_town else ""])),
        "phone": tags.get("phone") or tags.get("contact:phone", ""),
        "openingHours": tags.get("opening_hours", ""),
        "website": find_website(name, tags),
    }


def write_description(kind: str, cuisines: list[str]) -> str:
    """Say in a few words what the place is: "Restaurant: sushi, Japanese food"."""
    kind_name = NAME_BY_KIND.get(kind, kind.capitalize())
    foods = [name_food(cuisine) for cuisine in cuisines]
    # Two cuisines can be the same food, and "Ice cream shop: ice cream" says nothing new
    foods = [food for food in dict.fromkeys(foods) if food not in kind_name.lower()]
    return f"{kind_name}: {', '.join(foods)}" if foods else kind_name


def name_food(cuisine: str) -> str:
    if cuisine in NATIONAL_CUISINES:
        return f"{cuisine.title()} food"
    return FOOD_BY_CUISINE.get(cuisine, cuisine.replace("_", " "))


def add_missing_streets(places: list[dict], streets: list[dict]) -> None:
    """OpenStreetMap has no address for many places. The nearest street still helps to find them."""
    for place in places:
        if not place["address"]:
            nearest = min(streets, key=lambda street: measure_distance_to_street(place, street))
            place["address"] = f"Near {nearest['tags']['name']}"


def measure_distance_to_street(place: dict, street: dict) -> float:
    corners = [measure_metres(place, point["lat"], point["lon"]) for point in street["geometry"]]
    return min(measure_distance_to_line(start, end) for start, end in zip(corners, corners[1:]))


def measure_metres(place: dict, latitude: float, longitude: float) -> tuple[float, float]:
    """How far east and north of the place a point is."""
    degree_width = METRES_PER_DEGREE * math.cos(math.radians(place["latitude"]))
    return (longitude - place["longitude"]) * degree_width, (latitude - place["latitude"]) * METRES_PER_DEGREE


def measure_distance_to_line(start: tuple[float, float], end: tuple[float, float]) -> float:
    """The distance from the place, which is at (0, 0), to a straight piece of street."""
    east, north = end[0] - start[0], end[1] - start[1]
    length_squared = east**2 + north**2
    if length_squared == 0:
        return math.hypot(*start)
    # 0 is the start of the piece, 1 is its end
    nearest_part = max(0, min(1, -(start[0] * east + start[1] * north) / length_squared))
    return math.hypot(start[0] + nearest_part * east, start[1] + nearest_part * north)


def simplify_name(name: str) -> str:
    """Keep only letters and digits, so "Ches' Fish & Chips" and "CHES FISH CHIPS" are the same."""
    without_accents = unicodedata.normalize("NFD", name)
    return re.sub(r"[^a-z0-9]", "", without_accents.lower())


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
    is_near = math.hypot(*measure_metres(one, other["latitude"], other["longitude"])) < SAME_PLACE_METRES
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
    elements = [e for e in ask_openstreetmap(PLACES_QUERY) if e["tags"]["name"] not in REMOVED_PLACES]
    places = [describe_place(element) for element in elements + EXTRA_PLACES]
    places = add_ids(remove_doubles(places))
    add_missing_streets(places, ask_openstreetmap(STREET_QUERY))
    # One place on each line, so Git shows clearly which places changed
    lines = ",\n".join(json.dumps(place, ensure_ascii=True) for place in places)
    PLACES_FILE.write_text(f"[\n{lines}\n]\n", encoding="utf-8", newline="\n")
    print(f"Saved {len(places)} places in {PLACES_FILE} ({len(elements)} came from OpenStreetMap).")


if __name__ == "__main__":
    main()
