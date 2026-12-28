"""Checks the rules of tools/update_places.py, and the places it saved in site/places.json."""

import json

from tools.update_places import (
    PLACES_FILE,
    add_ids,
    add_missing_streets,
    describe_place,
    remove_doubles,
    write_description,
)

FEWEST_PLACES = 300
SOUTH, NORTH, WEST, EAST = 47.4, 47.7, -52.95, -52.55
GROUPS = {"restaurant", "fast-food", "cafe", "sweets", "bar"}


def make_element(name: str, latitude: float = 47.56, **more_tags: str) -> dict:
    return {"lat": latitude, "lon": -52.71, "tags": {"name": name, "amenity": "cafe", **more_tags}}


def make_street(name: str, latitude: float) -> dict:
    corners = [{"lat": latitude, "lon": -52.80}, {"lat": latitude, "lon": -52.60}]
    return {"tags": {"name": name}, "geometry": corners}


def test_every_saved_place_has_its_basic_facts():
    places = json.loads(PLACES_FILE.read_text(encoding="utf-8"))
    assert len(places) >= FEWEST_PLACES
    assert len({place["id"] for place in places}) == len(places)
    for place in places:
        assert place["name"] and place["description"] and place["address"], place["id"]
        assert place["group"] in GROUPS
        assert SOUTH < place["latitude"] < NORTH
        assert WEST < place["longitude"] < EAST


def test_a_description_says_the_kind_and_the_food_once():
    assert write_description("restaurant", ["sushi", "japanese"]) == "Restaurant: sushi, Japanese food"
    assert write_description("fast_food", ["pizza", "italian_pizza"]) == "Fast food: pizza"
    assert write_description("ice_cream", ["ice_cream"]) == "Ice cream shop"
    assert write_description("pub", []) == "Pub"


def test_food_that_openstreetmap_does_not_know_is_added():
    assert describe_place(make_element("Sushi Maki"))["description"] == "Cafe: sushi"


def test_a_place_without_an_address_gets_the_nearest_street():
    # The place is far from the ends of the near street, but close to its middle
    places = [{"latitude": 47.56, "longitude": -52.70, "address": ""},
              {"latitude": 47.56, "longitude": -52.70, "address": "1 Test Road"}]
    add_missing_streets(places, [make_street("Far Street", 47.60), make_street("Near Street", 47.561)])
    assert [place["address"] for place in places] == ["Near Near Street", "1 Test Road"]


def test_a_place_that_is_twice_on_the_map_is_kept_once_with_more_facts():
    point = describe_place(make_element("Test Cafe"))
    building = describe_place(make_element("Test cafe", latitude=47.5601, phone="123"))
    branch = describe_place(make_element("Test Cafe", latitude=47.60))
    kept_places = add_ids(remove_doubles([point, building, branch]))
    assert sorted(place["id"] for place in kept_places) == ["test-cafe", "test-cafe-2"]
    assert "123" in {place["phone"] for place in kept_places}


def test_only_real_web_addresses_are_kept():
    assert describe_place(make_element("A", website="javascript:alert(1)"))["website"] == ""
    assert describe_place(make_element("A", website="https://flamingskillet.com"))["website"] == ""
    assert describe_place(make_element("A", website="https://a.example"))["website"] == "https://a.example"
