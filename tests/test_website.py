"""Checks the page in a hidden Microsoft Edge, with invented places and without the internet."""

import re
import threading

import pytest
from playwright.sync_api import Page, expect, sync_playwright

from tools.example_places import EXAMPLE_PLACES
from tools.start_site import make_server

PLACES_AT_THE_START = len(EXAMPLE_PLACES) - 1
CHOWDER_HOUSE = "Example Chowder House"


@pytest.fixture
def empty_page():
    # Port 0 means: any free port, so a test never meets a copy the user has open
    server = make_server(0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1300, "height": 800},
                                base_url=f"http://127.0.0.1:{server.server_port}")
        page_errors = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        # The map pictures come from the internet, which tests must not use
        page.route("https://**", lambda route: route.abort())
        yield page
        browser.close()
    server.shutdown()
    server.server_close()
    assert page_errors == []


@pytest.fixture
def page(empty_page: Page) -> Page:
    empty_page.route("**/places.json", lambda route: route.fulfill(json=EXAMPLE_PLACES))
    empty_page.goto("/")
    expect(empty_page.locator(".pin")).to_have_count(len(EXAMPLE_PLACES))
    return empty_page


def test_the_real_places_are_all_on_the_map(empty_page: Page):
    empty_page.goto("/")
    expect(empty_page.locator("#list-title")).to_contain_text("in total")
    real_places = empty_page.request.get("/places.json").json()
    expect(empty_page.locator(".pin")).to_have_count(len(real_places))


def test_a_clear_message_when_the_places_do_not_load(empty_page: Page):
    empty_page.route("**/places.json", lambda route: route.fulfill(status=500))
    empty_page.goto("/")
    expect(empty_page.locator("#list-title")).to_contain_text("Cannot load the places")


def test_a_card_shows_the_basic_facts(page: Page):
    card = page.locator("#results .card", has_text=CHOWDER_HOUSE)
    for fact in ("Restaurant: seafood", "1 Example Street", "Mon-Sat 11:00-21:00", "Sun closed"):
        expect(card).to_contain_text(fact)
    expect(card.locator("a")).to_have_text(["+1-709-555-0100", "Website", "Directions"])


def test_the_list_follows_the_map(page: Page):
    expect(page.locator("#results .card")).to_have_count(PLACES_AT_THE_START)
    for _ in range(3):
        page.click(".leaflet-control-zoom-out")
        page.wait_for_timeout(400)  # Leaflet ignores clicks while the map moves
    expect(page.locator("#map")).to_have_class(re.compile("is-far"))
    expect(page.locator("#results .card")).to_have_count(len(EXAMPLE_PLACES))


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


def test_a_group_button_leaves_only_that_kind(page: Page):
    page.click("[data-group='bar']")
    expect(page.locator("#results .card-name")).to_have_text(["Invented Pub"])
    page.click("[data-group='']")
    expect(page.locator("#results .card")).to_have_count(PLACES_AT_THE_START)
