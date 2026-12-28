"""Turns the tags of OpenStreetMap into the facts that the website shows. update_places.py uses this file.

A tag is a name with a value, for example "amenity": "cafe".
"""

import re

from tools.place_fixes import BETTER_NAMES, BETTER_WEBSITES, MISSING_CUISINES, WRONG_WEBSITES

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
    "wings": "chicken wings", "dessert": "desserts",
}
NATIONAL_CUISINES = {
    "african", "american", "asian", "bangladeshi", "canadian", "caribbean", "chinese", "egyptian", "ethiopian",
    "european", "filipino", "french", "greek", "indian", "italian", "japanese", "korean", "latin_american", "lebanese",
    "mediterranean", "mexican", "middle_eastern", "pakistani", "persian", "syrian", "tex-mex", "thai", "vietnamese",
}
# The checkboxes on the website. site/index.html and site/css/site.css use the same words.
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


def describe_place(element: dict) -> dict:
    tags = element["tags"]
    # Buildings have their position in "center"
    position = element.get("center", element)
    kind = tags.get("amenity") or tags.get("shop") or tags.get("craft")
    if kind not in GROUP_BY_KIND:
        kind = tags.get("shop") or tags.get("craft")
    name = BETTER_NAMES.get(tags["name"].strip(), tags["name"].strip())
    town = tags.get("addr:city", "")
    street_address = write_street_address(tags)
    is_other_town = bool(town) and "john" not in town.lower()
    cuisines = tags.get("cuisine") or MISSING_CUISINES.get(name, "")
    if kind == "ice_cream" and "ice_cream" not in cuisines:
        cuisines = f"ice_cream;{cuisines}"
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


def write_street_address(tags: dict) -> str:
    # Some addresses have codes of a computer system after a "|"
    street_address = f"{tags.get('addr:housenumber', '')} {tags.get('addr:street', '')}".split("|")[0]
    return re.sub(r",? \d{4,}$", "", street_address.strip())


def write_description(kind: str, cuisines: list[str]) -> str:
    """Say in a few words what the place is: "Restaurant: sushi, Japanese food"."""
    kind_name = NAME_BY_KIND.get(kind, kind.capitalize())
    foods = [name_food(cuisine) for cuisine in cuisines]
    # Two cuisines can be the same food, and "Ice cream shop: ice cream" says nothing new
    foods = [food for food in dict.fromkeys(foods) if food not in kind_name.lower()]
    return f"{kind_name}: {', '.join(foods)}" if foods else kind_name


def name_food(cuisine: str) -> str:
    if cuisine in NATIONAL_CUISINES:
        return f"{cuisine.replace('_', ' ').title()} food"
    return FOOD_BY_CUISINE.get(cuisine, cuisine.replace("_", " "))


def find_website(name: str, tags: dict) -> str:
    """The place's own website is best. A page on Facebook or Instagram is better than nothing."""
    if name in BETTER_WEBSITES:
        return BETTER_WEBSITES[name]
    websites = [tags.get(tag, "") for tag in ("website", "contact:website", "contact:facebook")]
    return next((website for website in websites if is_usable_website(website)), "")


def is_usable_website(website: str) -> bool:
    if not website.lower().startswith(("http://", "https://")):
        return False
    if re.fullmatch(r"https?://(www\.)?(facebook|instagram)\.com/?", website.lower()):
        return False  # The front page of Facebook says nothing about the place
    short_address = re.sub(r"^https?://(www\.)?", "", website.lower())
    # The dot also finds other names in front: "restaurant.vpweb.ca"
    return not any(short_address.startswith(wrong) or f".{wrong}" in short_address for wrong in WRONG_WEBSITES)
