"""Checks menu_map/menu_store.py: how long menus are kept, and what happens on errors."""

import pytest

from menu_map.menu_store import (
    MENU_IS_FRESH_SECONDS,
    SHORTEST_WAIT_SECONDS,
    MenuStore,
    find_typical_price,
)
from menu_map.menu_types import Dish, MenuReadError, MenuSection
from menu_map.restaurants import RESTAURANTS


class FakeWebsite:
    """Counts how often it is read, and can be switched off."""

    def __init__(self):
        self.read_count = 0
        self.error: Exception | None = None

    def read(self, _restaurant) -> list[MenuSection]:
        self.read_count += 1
        if self.error:
            raise self.error
        return [
            MenuSection("Mains", [Dish("Soup of the Day", "$9", 9.0), Dish("Pie", "$20", 20.0)]),
            MenuSection("Offers", [Dish("Gone", "$5", 5.0, is_sold_out=True)], is_special=True),
        ]


@pytest.fixture
def website(fake_reader) -> FakeWebsite:
    website = FakeWebsite()
    fake_reader(website.read)
    return website


@pytest.fixture
def clock() -> list[float]:
    """The time in seconds, in a list so that a test can change it."""
    return [1000.0]


@pytest.fixture
def store(clock) -> MenuStore:
    return MenuStore(clock=lambda: clock[0])


def test_a_fresh_menu_is_not_downloaded_again(store, clock, website):
    store.get_menu(RESTAURANTS[0])
    clock[0] += MENU_IS_FRESH_SECONDS - 1
    store.get_menu(RESTAURANTS[0])
    assert website.read_count == 1
    clock[0] += 2
    store.get_menu(RESTAURANTS[0])
    assert website.read_count == 2


def test_read_again_waits_at_least_the_shortest_time(store, clock, website):
    store.get_menu(RESTAURANTS[0])
    store.get_menu(RESTAURANTS[0], wants_new=True)
    assert website.read_count == 1
    clock[0] += SHORTEST_WAIT_SECONDS + 1
    store.get_menu(RESTAURANTS[0], wants_new=True)
    assert website.read_count == 2


def test_an_old_menu_is_shown_and_marked_when_the_website_fails(store, clock, website):
    store.get_menu(RESTAURANTS[0])
    website.error = MenuReadError("down")
    clock[0] += MENU_IS_FRESH_SECONDS + 1
    menu = store.get_menu(RESTAURANTS[0])
    assert menu["isOld"] is True
    assert menu["sections"]


def test_a_failing_website_is_not_asked_again_at_once(store, clock, website):
    website.error = MenuReadError("down")
    for _ in range(3):
        with pytest.raises(MenuReadError):
            store.get_menu(RESTAURANTS[0])
    assert website.read_count == 1
    website.error = None
    clock[0] += SHORTEST_WAIT_SECONDS + 1
    assert store.get_menu(RESTAURANTS[0])["isOld"] is False


def test_a_crash_in_a_reader_becomes_a_clear_message(store, website):
    website.error = KeyError("price")
    with pytest.raises(MenuReadError, match="cannot read it"):
        store.get_menu(RESTAURANTS[0])


def test_specials_come_first_and_sold_out_dishes_are_not_for_today(store, website):
    offers, mains = store.get_menu(RESTAURANTS[0])["sections"]
    assert offers["name"] == "Offers"
    assert offers["dishes"][0]["isToday"] is False
    assert [dish["isToday"] for dish in mains["dishes"]] == [True, False]


def test_typical_price_ignores_sauces_and_party_trays():
    prices = [1.5, 2.0, 12.0, 16.0, 20.0, 150.0]
    assert find_typical_price([Dish("x", lowest_price=price) for price in prices]) == 16.0
    assert find_typical_price([]) is None
