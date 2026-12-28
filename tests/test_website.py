"""Checks the page in a hidden Microsoft Edge, with invented places and without the internet."""

import re

import pytest
from playwright.sync_api import Page, expect

from tools.data_files import read_map_settings, read_places
from tools.example_places import EXAMPLE_PLACES
from tools.hidden_browser import open_browser_page

# Pins stand on whole pixels
ROUNDING_DEGREES = 0.002
MAP_MOVE_MS = 400
SCROLL_MS = 60
# Two or three loads, so far from all of the more than 450 rows
MOST_ROWS_AT_THE_START = 80
# The two branches of the invented chain share one row
EXAMPLE_ROWS = len(EXAMPLE_PLACES) - 1
CHAIN = "Pretend Subs"
CHOWDER_HOUSE = "Example Chowder House"


@pytest.fixture
def empty_page():
    with open_browser_page(viewport={"width": 1300, "height": 800}) as page:
        # The map pictures come from the internet, which tests must not use
        page.route("https://**", lambda route: route.abort())
        yield page


@pytest.fixture
def page(empty_page: Page) -> Page:
    empty_page.route("**/places.json", lambda route: route.fulfill(json=EXAMPLE_PLACES))
    empty_page.goto("/")
    expect(empty_page.locator(".pin")).to_have_count(len(EXAMPLE_PLACES))
    return empty_page


def test_the_real_places_are_all_on_the_map(empty_page: Page):
    empty_page.goto("/")
    real_places = read_places()
    expect(empty_page.locator("#list-title")).to_have_text(f"{len(real_places)} places")
    expect(empty_page.locator(".pin")).to_have_count(len(real_places))
    # The pins appear in groups, and none may stay behind
    expect(empty_page.locator(".pin.is-waiting")).to_have_count(0)


def test_a_clear_message_when_the_places_do_not_load(empty_page: Page):
    empty_page.route("**/places.json", lambda route: route.fulfill(status=500))
    empty_page.goto("/")
    expect(empty_page.locator("#list-title")).to_contain_text("Cannot load the places")


def test_a_card_shows_the_basic_facts(page: Page):
    card = page.locator("#results .card", has_text=CHOWDER_HOUSE)
    for fact in ("Restaurant: seafood", "1 Example Street", "Mon-Sat 11:00-21:00", "Sun closed"):
        expect(card).to_contain_text(fact)
    expect(card.locator("a")).to_have_text(["+1-709-555-0100", "Website", "Directions"])


def test_pins_and_cards_have_the_colour_of_their_category(page: Page):
    pub_colour = "rgb(47, 127, 143)"
    pin = page.locator(".pin[title='Invented Pub'] .pin-face")
    card = page.locator("#results .card", has_text="Invented Pub").locator(".card-icon")
    expect(pin).to_have_css("background-color", pub_colour)
    expect(card).to_have_css("background-color", pub_colour)


def test_the_list_has_all_places_also_outside_the_screen(page: Page):
    expect(page.locator("#results .card")).to_have_count(EXAMPLE_ROWS)
    page.click(".leaflet-control-zoom-in")
    expect(page.locator("#results .card")).to_have_count(EXAMPLE_ROWS)


def test_a_long_list_grows_while_the_visitor_scrolls(empty_page: Page):
    empty_page.goto("/")
    rows = empty_page.locator("#results > *")
    expect(rows.nth(19)).to_be_attached()
    empty_page.wait_for_timeout(MAP_MOVE_MS)
    assert rows.count() < MOST_ROWS_AT_THE_START
    places = read_places()
    row_count = len({place["chain"] or place["id"] for place in places})
    list_end = empty_page.locator("#list-end")
    for _ in range(row_count):
        if rows.count() == row_count:
            break
        empty_page.locator("#panel").evaluate("panel => panel.scrollTo(0, panel.scrollHeight)")
        empty_page.wait_for_timeout(SCROLL_MS)
    expect(rows).to_have_count(row_count)
    expect(list_end).to_be_hidden()


def test_a_chain_is_one_row_that_opens_its_branches(page: Page):
    chain = page.locator("#results .chain")
    expect(chain).to_contain_text("2 places")
    expect(page.locator(".branches")).to_have_count(0)
    chain.get_by_role("button", name=CHAIN).click()
    expect(chain.locator(".branches .card-name")).to_have_text(["5 Example Street", "90 Sample Avenue"])
    expect(page.locator(".pin.is-highlighted")).to_have_count(2)
    chain.get_by_role("button", name="90 Sample Avenue").click()
    expect(page.locator(".leaflet-popup .card")).to_contain_text("90 Sample Avenue")
    chain.get_by_role("button", name=CHAIN).click()
    expect(page.locator(".branches")).to_have_count(0)
    expect(page.locator(".pin.is-highlighted")).to_have_count(0)


def test_a_search_that_finds_one_branch_shows_it_as_a_place(page: Page):
    page.fill("#search-box", "subs sample avenue")
    expect(page.locator("#results .chain")).to_have_count(0)
    expect(page.locator("#results .card")).to_contain_text("90 Sample Avenue")


@pytest.mark.parametrize("width, height", [(390, 844), (1300, 800), (1920, 1080)])
def test_the_map_cannot_leave_the_area(page: Page, width: int, height: int):
    page.set_viewport_size({"width": width, "height": height})
    edges = read_map_settings()["mapEdges"]
    zoom_out = page.locator(".leaflet-control-zoom-out")
    while zoom_out.get_attribute("aria-disabled") == "false":
        zoom_out.click()
        page.wait_for_timeout(MAP_MOVE_MS)
    # Far away, the pins are small dots
    expect(page.locator("#map")).to_have_class(re.compile("is-far"))
    for right, down in [(1, 1), (-1, -1)]:
        drag_map_to_its_edge(page, right, down)
        west, east = read_map_edges(page)
        assert west >= edges["west"] - ROUNDING_DEGREES
        assert east <= edges["east"] + ROUNDING_DEGREES


def drag_map_to_its_edge(page: Page, right: int, down: int) -> None:
    box = page.locator("#map").bounding_box()
    middle_x, middle_y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    for _ in range(5):
        page.mouse.move(middle_x, middle_y)
        page.mouse.down()
        page.mouse.move(middle_x + right * box["width"] / 2.2, middle_y + down * box["height"] / 2.2, steps=4)
        page.mouse.up()
    page.wait_for_timeout(MAP_MOVE_MS)


def read_map_edges(page: Page) -> tuple[float, float]:
    """Calculate the west and east edge of the map from the positions of two pins."""
    box = page.locator("#map").bounding_box()
    first, second = EXAMPLE_PLACES[0], EXAMPLE_PLACES[-1]
    # A pin has no size of its own, so its left edge is exactly its place
    first_x, second_x = (page.locator(f'.pin[title="{place["name"]}"]').evaluate("pin => pin.getBoundingClientRect().x")
                         for place in (first, second))
    degrees_per_pixel = (first["longitude"] - second["longitude"]) / (first_x - second_x)
    west = first["longitude"] - (first_x - box["x"]) * degrees_per_pixel
    return west, west + box["width"] * degrees_per_pixel


def test_a_click_on_a_name_or_a_pin_opens_the_card_on_the_map(page: Page):
    page.click(f".card-name:has-text('{CHOWDER_HOUSE}')")
    expect(page.locator(".leaflet-popup .card")).to_contain_text("Restaurant: seafood")
    page.click(".leaflet-popup-close-button")
    expect(page.locator(".leaflet-popup")).to_have_count(0)
    page.click(f".pin[title='{CHOWDER_HOUSE}'] .pin-face")
    expect(page.locator(".leaflet-popup .card")).to_contain_text(CHOWDER_HOUSE)


def test_search_finds_names_food_and_streets_everywhere(page: Page):
    for search_text, name in [("cafe", "Placeholder Caf\u00e9"), ("japanese", "Imaginary Sushi"),
                              ("sample road", "Imaginary Sushi"), ("far tacos", "<b>Far Away Tacos</b>")]:
        page.fill("#search-box", search_text)
        # The exact text also shows that names are never used as HTML
        expect(page.locator("#results .card-name")).to_have_text([name])
        expect(page.locator(".pin:not(.is-hidden)")).to_have_count(1)


def test_search_does_not_need_the_exact_way_to_write_a_name(page: Page):
    for search_text, name in [("number 4", "No.4 Made Up Bistro"), ("#4", "No.4 Made Up Bistro"),
                              ("No 4", "No.4 Made Up Bistro"), ("chowderhouse", CHOWDER_HOUSE)]:
        page.fill("#search-box", search_text)
        expect(page.locator("#results .card-name")).to_have_text([name])


def test_a_link_says_when_it_opens_facebook(page: Page):
    links = page.locator("#results .card", has_text="Invented Pub").locator("a")
    expect(links).to_have_text(["Facebook", "Directions"])


def test_several_kinds_can_be_ticked_at_the_same_time(page: Page):
    names = page.locator("#results .card-name")
    all_box = page.get_by_label("All", exact=True)
    expect(all_box).to_be_checked()
    all_box.uncheck()
    expect(names).to_have_count(0)
    expect(page.locator("#list-title")).to_contain_text("Tick a kind of place")
    page.get_by_label("Pubs and bars").check()
    page.get_by_label("Cafes").check()
    expect(names).to_have_text(["Placeholder Caf\u00e9", "Invented Pub"])
    expect(page.locator(".pin:not(.is-hidden)")).to_have_count(2)
    expect(all_box).to_have_js_property("indeterminate", True)
    all_box.check()
    expect(names).to_have_count(EXAMPLE_ROWS)


def test_a_ticked_food_shows_only_that_food(page: Page):
    names = page.locator("#results .card-name")
    page.click("#food-choices summary")
    page.get_by_role("checkbox", name="Pizza and Italian").check()
    expect(names).to_have_text(["Test Kitchen Pizza"])
    page.get_by_role("checkbox", name="Burgers").check()
    expect(names).to_have_text(["Test Kitchen Pizza", "Pretend Burgers"])
    expect(page.locator("#food-summary")).to_have_text("Pizza and Italian, Burgers")
    # Kinds of places and food work together
    page.get_by_role("checkbox", name="Restaurants").uncheck()
    expect(names).to_have_text(["Pretend Burgers"])
    expect(page.locator(".pin:not(.is-hidden)")).to_have_count(1)
    expect(page.locator("#food-boxes label", has_text="Pizza").locator(".food-count")).to_have_text("0")
    page.get_by_role("button", name="Show every food again").click()
    expect(names).to_have_count(
        len({place["name"] for place in EXAMPLE_PLACES if place["category"] != "restaurant"}))


def test_the_food_boxes_start_closed(page: Page):
    burgers_box = page.locator("#food-boxes input[value='burgers']")
    expect(burgers_box).to_be_hidden()
    page.click("#food-choices summary")
    expect(burgers_box).to_be_visible()
