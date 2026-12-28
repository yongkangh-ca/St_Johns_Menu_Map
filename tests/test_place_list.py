"""Checks menu_map/place_list.py, places.json, and the rules of tools/update_places.py."""

from menu_map.menu_sources import MENU_SOURCES
from menu_map.place_list import load_places, simplify_name
from tools.update_places import add_ids, describe_place, remove_doubles

FEWEST_PLACES = 300
SOUTH, NORTH, WEST, EAST = 47.4, 47.7, -52.95, -52.55


def make_element(name: str, latitude: float = 47.56, **more_tags: str) -> dict:
    return {"lat": latitude, "lon": -52.71, "tags": {"name": name, "amenity": "cafe", **more_tags}}


def test_all_places_are_near_the_city_and_have_an_id_of_their_own():
    places = load_places()
    assert len(places) >= FEWEST_PLACES
    assert len({place["id"] for place in places}) == len(places)
    for place in places:
        assert SOUTH < place["latitude"] < NORTH
        assert WEST < place["longitude"] < EAST


def test_every_menu_belongs_to_a_place():
    used_menu_ids = {place["menuId"] for place in load_places()}
    assert [source.id for source in MENU_SOURCES if source.id not in used_menu_ids] == []


def test_branches_with_menus_of_their_own_get_the_right_one():
    menu_ids = {
        place["address"]: place["menuId"] for place in load_places() if place["name"] == "Sushi Island"
    }
    assert menu_ids["50 White Rose Drive"] == "sushi-island-white-rose"
    assert len(set(menu_ids.values())) == len(menu_ids)


def test_names_are_compared_without_signs_and_accents():
    assert simplify_name("Ches' Caf\u00e9") == simplify_name("CHES CAFE")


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
