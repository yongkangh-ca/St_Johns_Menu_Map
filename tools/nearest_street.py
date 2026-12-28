"""Finds the nearest street for places without an address. update_places.py uses this file."""

import itertools
import math

from tools.distance import measure_metres


def add_missing_streets(places: list[dict], streets: list[dict]) -> None:
    """OpenStreetMap has no address for many places. The nearest street still helps to find them."""
    for place in places:
        if not place["address"]:
            nearest = min(streets, key=lambda street: measure_distance_to_street(place, street))
            place["address"] = f"Near {nearest['tags']['name']}"


def measure_distance_to_street(place: dict, street: dict) -> float:
    corners = [measure_metres(place, point["lat"], point["lon"]) for point in street["geometry"]]
    return min(measure_distance_to_line(start, end) for start, end in itertools.pairwise(corners))


def measure_distance_to_line(start: tuple[float, float], end: tuple[float, float]) -> float:
    """The distance from the place, which is at (0, 0), to a straight piece of street."""
    east, north = end[0] - start[0], end[1] - start[1]
    length_squared = east**2 + north**2
    if length_squared == 0:
        return math.hypot(*start)
    # 0 is the start of the piece, 1 is its end
    nearest_part = max(0, min(1, -(start[0] * east + start[1] * north) / length_squared))
    return math.hypot(start[0] + nearest_part * east, start[1] + nearest_part * north)
