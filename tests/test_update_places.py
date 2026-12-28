"""Checks the rules of tools/update_places.py, and the places it saved in site/data/."""

from tools.data_files import read_categories, read_map_settings, read_places
from tools.describe_place import describe_place, is_usable_website, write_description, write_street_address
from tools.nearest_street import add_missing_streets
from tools.update_places import (
    add_chain_websites,
    add_food_categories,
    add_ids,
    is_removed,
    remove_doubles,
)

FEWEST_PLACES = 550
# Most places have a website, or a page on Facebook
FEWEST_WEBSITES = 500
# The website has boxes for cafes and bars, so these need no box for food
TAGS_WITHOUT_A_CATEGORY = {"coffee_shop", "tea", "cocktails", "wine", "whisky", "beer", "tapas", "french", "european"}


def make_element(name: str, latitude: float = 47.56, **more_tags: str) -> dict:
    return {"lat": latitude, "lon": -52.71, "tags": {"name": name, "amenity": "cafe", **more_tags}}


def make_street(name: str, latitude: float) -> dict:
    corners = [{"lat": latitude, "lon": -52.80}, {"lat": latitude, "lon": -52.60}]
    return {"tags": {"name": name}, "geometry": corners}


def test_every_saved_place_has_its_basic_facts():
    places = read_places()
    edges = read_map_settings()["mapEdges"]
    category_ids = {category["id"] for category in read_categories()["categories"]}
    assert len(places) >= FEWEST_PLACES
    assert len([place for place in places if place["website"]]) >= FEWEST_WEBSITES
    assert len({place["id"] for place in places}) == len(places)
    for place in places:
        assert place["name"] and place["description"] and place["address"], place["id"]
        assert place["category"] in category_ids
        assert edges["south"] < place["latitude"] < edges["north"]
        assert edges["west"] < place["longitude"] < edges["east"]


def test_every_tag_belongs_to_a_food_category():
    known_tags = {tag for category in read_categories()["foodCategories"] for tag in category["tags"]}
    tags = {tag for place in read_places() for tag in place["tags"]}
    assert tags - known_tags - TAGS_WITHOUT_A_CATEGORY == set()


def test_the_saved_food_categories_fit_the_tags():
    # Fails when categories.json changed, but update_places.py did not run after that
    places = read_places()
    saved_categories = [place["foodCategories"] for place in places]
    add_food_categories(places)
    assert [place["foodCategories"] for place in places] == saved_categories


def test_an_ice_cream_shop_sells_ice_cream():
    shop = describe_place(make_element("Test Cones", amenity="ice_cream"))
    assert (shop["tags"], shop["description"]) == (["ice_cream"], "Ice cream shop")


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


def test_wrong_websites_are_found_with_any_name_in_front():
    assert is_usable_website("https://example.com/menu")
    assert not is_usable_website("http://www.luckysrestaurantnl.com/")
    assert not is_usable_website("http://my-place.vpweb.ca")
    assert not is_usable_website("https://Instagram.com/")


def test_a_branch_gets_the_website_of_its_chain():
    places = [describe_place(make_element("Subway")), describe_place(make_element("Subwayside Cafe"))]
    add_chain_websites(places)
    assert [place["website"] for place in places] == ["https://www.subway.com/", ""]


def test_one_branch_can_be_removed_by_its_address():
    address = {"addr:housenumber": "5", "addr:street": "Roe Avenue"}
    assert is_removed(make_element("KFC", **address))
    assert not is_removed(make_element("KFC"))


def test_computer_codes_are_left_out_of_an_address():
    assert write_street_address({"addr:street": "1 Test Road, 80565|108463"}) == "1 Test Road"
