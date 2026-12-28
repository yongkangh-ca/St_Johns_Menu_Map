"""Puts the places of Overture Maps together with those of OpenStreetMap. update_places.py uses this.

OpenStreetMap is the base, because people check its places on the street. Overture fills in missing
facts, and adds the places that OpenStreetMap does not have.
"""

import math
import re
import unicodedata

METRES_PER_DEGREE = 111_320
# Two sources never put a place on exactly the same point, and sometimes differ in its house number
SAME_SPOT_METRES = 75
# Without a house number to compare. The two ends of the Avalon Mall are this far from each other.
SAME_MALL_METRES = 400
# With the same house number, a place may even be on the wrong end of a shopping centre
SAME_ADDRESS_METRES = 1_500
# Below this, most places in Overture closed long ago (checked with places we know)
SURE_ENOUGH = 0.81
STREET_WORDS = "road|street|avenue|drive|lane|square|place|crescent|boulevard|parkway"
# Words that one source writes and the other leaves out
EXTRA_WORDS = {
    "a", "and", "at", "bar", "bistro", "cafe", "canada", "co", "company", "eatery", "famous", "grill", "in",
    "inc", "johns", "lounge", "ltd", "nl", "of", "on", "pub", "resto", "restaurant", "restaurants", "st", "takeout", "the",
}


def merge_places(places: list[dict], overture_places: list[dict]) -> list[dict]:
    """`overture_places` have a "confidence", and the surest ones come first."""
    merged_places = [dict(place) for place in places]
    for new_place in overture_places:
        confidence = new_place["confidence"]
        facts = {name: value for name, value in new_place.items() if name != "confidence"}
        known_place = find_same_place(facts, merged_places)
        if known_place:
            fill_missing_facts(known_place, facts)
        elif confidence >= SURE_ENOUGH:
            merged_places.append(facts)
    return merged_places


def find_same_place(place: dict, known_places: list[dict]) -> dict | None:
    same_places = [known for known in known_places if is_same_place(place, known)]
    return min(same_places, key=lambda known: measure_distance(place, known), default=None)


def is_same_place(one: dict, other: dict) -> bool:
    if not have_same_name(one["name"], other["name"]):
        return False
    if one["address"] and one["address"].lower() == other["address"].lower():
        return True
    distance = measure_distance(one, other)
    if distance > SAME_ADDRESS_METRES:
        return False
    first_house, second_house = find_house_number(one["address"]), find_house_number(other["address"])
    if first_house and second_house:
        return first_house == second_house or distance < SAME_SPOT_METRES
    return distance < SAME_MALL_METRES


def have_same_name(one: str, other: str) -> bool:
    """"VU Resto & Bar" and "Vu Restaurant Seafood & Grill" are the same: all words of one are in the other."""
    first_words, second_words = find_main_words(one), find_main_words(other)
    if "".join(first_words) == "".join(second_words):
        return True
    return set(first_words) <= set(second_words) or set(second_words) <= set(first_words)


def find_main_words(name: str) -> list[str]:
    words = split_into_words(name)
    # "The Pub" has only extra words, so keep them all
    return [word for word in words if word not in EXTRA_WORDS] or words


def split_into_words(text: str) -> list[str]:
    """Without accents and signs: "Ches' Cafe & Co." becomes ["ches", "cafe", "co"]."""
    without_accents = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode()
    # "A&W" and "Ches's" are one word, "Fish & Chips" is two
    joined_text = re.sub(r"(?<=\w)[&'`.](?=\w)", "", without_accents.lower().replace("'s ", "s "))
    return re.findall(r"[a-z0-9]+", joined_text)


def find_house_number(address: str) -> str:
    """The 48 in "Avalon Mall, 48 Kenmount Road" and in "Unit 2 - 48 Kenmount Road"."""
    found = re.search(rf"(\d+)[a-z]? [^\d,]*\b({STREET_WORDS})\b", address.lower()) or re.match(r"(\d+)", address)
    return found[1] if found else ""


def fill_missing_facts(place: dict, other: dict) -> None:
    for name in ("phone", "address", "openingHours"):
        place[name] = place[name] or other[name]
    if not place["website"] or (is_social_page(place["website"]) and other["website"]):
        place["website"] = other["website"]
    # "Restaurant" says less than "Restaurant: seafood"
    if not place["cuisines"] and other["cuisines"] and place["group"] == other["group"]:
        place["cuisines"], place["description"] = other["cuisines"], other["description"]


def is_social_page(website: str) -> bool:
    return bool(re.search(r"//([\w-]+\.)?(facebook|instagram)\.com/", website.lower()))


def measure_distance(one: dict, other: dict) -> float:
    return math.hypot(*measure_metres(one, other["latitude"], other["longitude"]))


def measure_metres(place: dict, latitude: float, longitude: float) -> tuple[float, float]:
    """How far east and north of the place a point is."""
    degree_width = METRES_PER_DEGREE * math.cos(math.radians(place["latitude"]))
    return (longitude - place["longitude"]) * degree_width, (latitude - place["latitude"]) * METRES_PER_DEGREE
