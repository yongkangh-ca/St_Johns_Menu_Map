"""Checks how tools/find_chains.py finds the branches of a chain."""

from tools.find_chains import add_chain_names


def find_chains(*names: str) -> list[str]:
    places = [{"name": name} for name in names]
    add_chain_names(places)
    return [place["chain"] for place in places]


def test_places_with_the_same_name_are_a_chain():
    assert find_chains("Test Pizza", "Other Cafe", "Test Pizza") == ["Test Pizza", "", "Test Pizza"]


def test_a_chain_has_its_most_common_name():
    assert find_chains("Tests Pizza", "Test's Pizza", "Test's Pizza") == ["Test's Pizza"] * 3


def test_corrections_by_hand_are_used():
    assert find_chains("Cojones", "Cojones Tacos & Tequila") == ["Cojones", "Cojones"]
    assert find_chains("Red Pepper", "Red Pepper Restaurant") == ["", ""]
