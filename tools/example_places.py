"""Invented places, for the tests and for the picture in README.md."""

from tools.find_chains import add_chain_names
from tools.update_places import add_food_categories


def invent_place(name: str, category: str, description: str, cuisine: str, latitude: float, longitude: float,
                 **more_facts: str) -> dict:
    return {
        "id": name.lower().replace(" ", "-"), "name": name, "category": category, "description": description,
        "tags": [cuisine], "latitude": latitude, "longitude": longitude, "address": "1 Example Street",
        "phone": "", "openingHours": "", "website": "", **more_facts,
    }


EXAMPLE_PLACES = [
    invent_place("Example Chowder House", "restaurant", "Restaurant: seafood", "seafood", 47.5655, -52.7075,
                 phone="+1-709-555-0100", openingHours="Mo-Sa 11:00-21:00; Su off", website="https://example.com/"),
    invent_place("Sample Fish Shop", "fast-food", "Fast food: fish and chips", "fish_and_chips", 47.5745, -52.7235),
    invent_place("Test Kitchen Pizza", "restaurant", "Restaurant: pizza", "pizza", 47.5570, -52.7400),
    invent_place("Placeholder Caf\u00e9", "cafe", "Cafe: coffee", "coffee_shop", 47.5800, -52.7100),
    invent_place("Imaginary Sushi", "restaurant", "Restaurant: sushi, Japanese food", "sushi", 47.5600, -52.7280,
                 address="Near Sample Road"),
    invent_place("Pretend Burgers", "fast-food", "Fast food: burgers", "burger", 47.5705, -52.7380),
    invent_place("Invented Pub", "bar", "Pub", "", 47.5590, -52.7130,
                 website="https://www.Facebook.com/example"),
    invent_place("No.4 Made Up Bistro", "restaurant", "Restaurant", "", 47.5630, -52.7330),
    invent_place("Made Up Donuts", "sweets", "Bakery: donuts", "donut", 47.5545, -52.7255),
    invent_place("Pretend Subs", "fast-food", "Fast food: sandwiches", "sandwich", 47.5760, -52.7330,
                 address="5 Example Street"),
    invent_place("Pretend Subs", "fast-food", "Fast food: sandwiches", "sandwich", 47.5640, -52.7190,
                 id="pretend-subs-2", address="90 Sample Avenue"),
    # Outside the part of the map that shows at the start
    invent_place("<b>Far Away Tacos</b>", "restaurant", "Restaurant: Mexican food", "mexican", 47.4800, -52.8800),
]
add_food_categories(EXAMPLE_PLACES)
add_chain_names(EXAMPLE_PLACES)
