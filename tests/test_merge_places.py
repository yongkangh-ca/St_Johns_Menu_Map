"""Checks how tools/merge_places.py joins two collections of places, and how Overture's words are rewritten."""

from tools.merge_places import SURE_ENOUGH, find_house_number, have_same_name, is_social_page, merge_places
from tools.overture_places import write_full_street_words, write_phone


def make_place(name: str, address: str = "", latitude: float = 47.56, **more_facts) -> dict:
    return {"name": name, "address": address, "latitude": latitude, "longitude": -52.71, "group": "cafe",
            "cuisines": [], "description": "Cafe", "phone": "", "openingHours": "", "website": "", **more_facts}


def test_the_same_place_is_joined_and_its_missing_facts_are_filled():
    known = make_place("Test Cafe", "1 Test Road", website="https://www.facebook.com/test")
    new = make_place("The Test Restaurant", "1 Test Road", phone="123", website="https://test.example", confidence=0.3)
    [place] = merge_places([known], [new])
    assert (place["name"], place["phone"], place["website"]) == ("Test Cafe", "123", "https://test.example")


def test_only_places_that_surely_exist_are_added():
    sure = make_place("Sure Cafe", confidence=SURE_ENOUGH)
    unsure = make_place("Unsure Diner", confidence=SURE_ENOUGH - 0.01)
    assert [place["name"] for place in merge_places([], [sure, unsure])] == ["Sure Cafe"]


def test_two_branches_stay_two_places():
    # 0.002 degrees are about 220 metres
    branches = [make_place("Test Cafe", "1 Test Road", confidence=1),
                make_place("Test Cafe", "90 Test Road", latitude=47.562, confidence=1)]
    assert len(merge_places([], branches)) == 2


def test_names_are_the_same_without_signs_and_extra_words():
    assert have_same_name("VU Resto & Bar", "Vu Restaurant")
    assert have_same_name("Ches's Fish & Chips", "Ches's Famous Fish and Chips")
    assert not have_same_name("Pizza House", "Pizza Express")


def test_the_house_number_is_found_after_the_name_of_a_shopping_centre():
    assert find_house_number("Avalon Mall, 48 Kenmount Road") == "48"
    assert find_house_number("Unit 2 - 26 Gibson Drive, Mount Pearl") == "26"
    assert find_house_number("Near Water Street") == ""


def test_social_pages_are_known():
    assert is_social_page("https://www.Facebook.com/test")
    assert not is_social_page("https://test.example/facebook")


def test_overture_words_are_written_like_openstreetmap():
    assert write_phone("+17095550100") == "+1-709-555-0100"
    assert write_full_street_words("12 St. Clare Ave, Unit 3") == "12 St. Clare Avenue, Unit 3"
