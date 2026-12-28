"""Measures distances between places, in metres. Good enough for one city, where the earth is nearly flat."""

import math

METRES_PER_DEGREE = 111_320


def measure_distance(one: dict, other: dict) -> float:
    return math.hypot(*measure_metres(one, other["latitude"], other["longitude"]))


def measure_metres(place: dict, latitude: float, longitude: float) -> tuple[float, float]:
    """How far east and north of the place a point is."""
    degree_width = METRES_PER_DEGREE * math.cos(math.radians(place["latitude"]))
    return (longitude - place["longitude"]) * degree_width, (latitude - place["latitude"]) * METRES_PER_DEGREE
