"""Checks the web server (app.py), and the page itself in a hidden Microsoft Edge."""

import re
import threading

import pytest
from playwright.sync_api import Page, expect, sync_playwright
from werkzeug.serving import make_server

import app as website
from menu_map.menu_sources import MENU_SOURCES, MENU_SOURCES_BY_ID
from menu_map.menu_store import MenuStore
from menu_map.menu_types import Dish, MenuDocument, MenuReadError, MenuSection

BROKEN_MENU_ID = "bigs"
PICTURE_MENU_ID = "yellowbelly"
PDF_MENU_ID = "the-rock"
WAIT_FOR_LIST_MS = 10_000
ONE_PIXEL_PICTURE = (
    "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
)


def read_fake_menu(source) -> list[MenuSection]:
    if source.id == BROKEN_MENU_ID:
        raise MenuReadError("The restaurant's website did not answer.")
    if source.id == PICTURE_MENU_ID:
        return [MenuSection("Printed menu", menu_picture_urls=[ONE_PIXEL_PICTURE])]
    if source.id == PDF_MENU_ID:
        return [MenuSection("Menu files", documents=[MenuDocument("Dinner", "https://example.com/dinner.pdf")])]
    return [
        MenuSection(
            "Mains",
            [
                Dish(f"Jalape\u00f1o pie of {source.id}", "$14.50", 14.5, image_url=ONE_PIXEL_PICTURE),
                Dish("<b>Not bold</b>", "$30.00", 30.0),
            ],
        ),
        MenuSection("Daily specials", [Dish("Cheap bowl", "$9.00", 9.0)], is_special=True),
    ]


@pytest.fixture
def client(fake_reader, monkeypatch):
    fake_reader(read_fake_menu)
    monkeypatch.setattr(website, "menu_store", MenuStore())
    return website.app.test_client()


def test_the_server_lists_all_places(client):
    assert client.get("/api/places").json == website.PLACES


def test_the_server_answers_errors_with_a_clear_message(client):
    assert client.get("/api/menus/nothing").status_code == 404
    broken = client.get(f"/api/menus/{BROKEN_MENU_ID}")
    assert broken.status_code == 502
    assert "did not answer" in broken.json["error"]


def test_the_health_check_reads_no_menus(client, fake_reader):
    fake_reader(lambda source: pytest.fail("a menu was read"))
    assert client.get("/health").text == "ok"


@pytest.fixture
def page(client):
    # Port 0 means: any free port, so a test never meets a copy the user has open
    server = make_server("127.0.0.1", 0, website.app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1300, "height": 800})
        page_errors = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        # The map pictures come from the internet, which tests must not use
        page.route("https://**", lambda route: route.abort())
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        expect(page.locator("#site-summary")).to_contain_text("read live from")
        yield page
        browser.close()
    server.shutdown()
    assert page_errors == []


def find_place(menu_id: str) -> dict:
    return next(place for place in website.PLACES if place["menuId"] == menu_id)


def open_place(page: Page, place: dict) -> None:
    page.evaluate("placeId => { window.location.hash = placeId; }", place["id"])
    expect(page.locator("#menu-view h2")).to_have_text(place["name"])


def test_all_places_are_on_the_map(page: Page):
    expect(page.locator(".pin")).to_have_count(len(website.PLACES))
    places_with_menu = [place for place in website.PLACES if place["menuId"]]
    expect(page.locator(".pin.has-menu")).to_have_count(len(places_with_menu))
    # Only the menus with a photo change the picture of their pin
    without_photo = {BROKEN_MENU_ID, PICTURE_MENU_ID, PDF_MENU_ID}
    expect(page.locator(".pin img")).to_have_count(
        sum(place["menuId"] not in without_photo for place in places_with_menu)
    )


def test_a_pin_photo_is_not_larger_than_its_pin(page: Page):
    photo_width = page.locator(".pin img").first.bounding_box()["width"]
    pin_width = page.locator(".pin.has-menu .pin-face").first.bounding_box()["width"]
    assert 0 < photo_width <= pin_width


def test_the_list_follows_the_map(page: Page):
    expect(page.locator(".card").first).to_be_visible()
    count_before = page.locator(".card").count()
    page.click(".leaflet-control-zoom-out")
    expect(page.locator("#map")).to_have_class(re.compile("is-far"))
    expect(page.locator(".card").nth(count_before)).to_be_visible(timeout=WAIT_FOR_LIST_MS)


def test_search_finds_dishes_without_special_letters_and_opens_them(page: Page):
    page.fill("#search-box", "jalapeno haveli")
    expect(page.locator(".card")).to_have_count(1)
    page.click(".dish-line")
    expect(page.locator("#menu-view h2")).to_have_text("Haveli Restaurant")
    expect(page.locator(".dish.is-found")).to_contain_text("pie of haveli")
    expect(page.locator(".pin.is-selected .pin-face")).to_be_visible()
    page.go_back()
    expect(page.locator(".card")).to_have_count(1)


def test_search_finds_places_by_name_and_hides_the_others_on_the_map(page: Page):
    page.fill("#search-box", "erin's pub")
    expect(page.locator(".card")).to_have_count(1)
    expect(page.locator(".pin:not(.is-hidden)")).to_have_count(1)


def test_an_open_place_stays_on_the_map_when_the_search_does_not_match_it(page: Page):
    page.fill("#search-box", "erin's pub")
    expect(page.locator(".card")).to_have_count(1)
    open_place(page, find_place("haveli"))
    expect(page.locator(".pin.is-selected .pin-face")).to_be_visible()


def test_a_dish_of_a_chain_is_listed_once_but_all_branches_match(page: Page):
    page.fill("#search-box", "pie of mary-browns")
    branches = [place for place in website.PLACES if place["menuId"] == "mary-browns"]
    expect(page.locator(".card")).to_have_count(len(branches))
    expect(page.locator(".dish-line")).to_have_count(1)


def test_the_today_filter_leaves_only_dishes_of_today(page: Page):
    page.check("#today-filter")
    page.fill("#search-box", "bowl")
    menus_without_dishes = 3
    expect(page.locator(".dish-line")).to_have_text(
        [re.compile("Cheap bowl")] * (len(MENU_SOURCES) - menus_without_dishes)
    )


def test_the_group_filter_leaves_only_bars(page: Page):
    page.select_option("#group-filter", "bar")
    bars = [place for place in website.PLACES if place["group"] == "bar"]
    expect(page.locator(".pin:not(.is-hidden)")).to_have_count(len(bars))


def test_menu_text_is_never_used_as_html(page: Page):
    open_place(page, find_place("haveli"))
    expect(page.locator(".dish", has_text="<b>Not bold</b>")).to_be_visible()


def test_a_photo_opens_large_and_closes(page: Page):
    open_place(page, find_place("haveli"))
    page.click(".dish-photo")
    expect(page.locator("#picture-viewer")).to_be_visible()
    page.click("#close-picture")
    expect(page.locator("#picture-viewer")).to_be_hidden()


def test_a_broken_menu_says_why_and_offers_the_website(page: Page):
    open_place(page, find_place(BROKEN_MENU_ID))
    expect(page.locator(".empty-note")).to_contain_text("did not answer")
    menu_url = MENU_SOURCES_BY_ID[BROKEN_MENU_ID].menu_url
    expect(page.locator(".empty-note a")).to_have_attribute("href", menu_url)


def test_menus_made_of_pictures_and_files_are_shown(page: Page):
    open_place(page, find_place(PICTURE_MENU_ID))
    expect(page.locator(".menu-picture")).to_have_count(1)
    open_place(page, find_place(PDF_MENU_ID))
    expect(page.locator(".documents a")).to_have_attribute("href", "https://example.com/dinner.pdf")


def test_a_place_without_a_menu_shows_its_facts_and_a_search_link(page: Page):
    open_place(page, next(place for place in website.PLACES if not place["menuId"] and place["phone"]))
    expect(page.locator(".menu-links a[href^='tel:']")).to_have_count(1)
    expect(page.locator(".empty-note a")).to_be_visible()
