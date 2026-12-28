"""Checks the web server (app.py), and the page itself in a hidden Microsoft Edge."""

import re
import threading

import pytest
from playwright.sync_api import Page, expect, sync_playwright
from werkzeug.serving import make_server

import app as website
from menu_map.menu_store import MenuStore
from menu_map.menu_types import Dish, MenuReadError, MenuSection
from menu_map.restaurants import RESTAURANTS

BROKEN_RESTAURANT_ID = "bigs"
ONE_PIXEL_PICTURE = (
    "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
)


def read_fake_menu(restaurant) -> list[MenuSection]:
    if restaurant.id == BROKEN_RESTAURANT_ID:
        raise MenuReadError("The restaurant's website did not answer.")
    if restaurant.id == "yellowbelly":
        return [MenuSection("Printed menu", menu_picture_urls=[ONE_PIXEL_PICTURE])]
    return [
        MenuSection(
            "Mains",
            [
                Dish(f"Jalape\u00f1o pie of {restaurant.id}", "$14.50", 14.5, image_url=ONE_PIXEL_PICTURE),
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


def test_the_server_lists_all_restaurants(client):
    assert len(client.get("/api/restaurants").json) == len(RESTAURANTS)


def test_the_server_answers_errors_with_a_clear_message(client):
    assert client.get("/api/restaurants/nothing/menu").status_code == 404
    broken = client.get(f"/api/restaurants/{BROKEN_RESTAURANT_ID}/menu")
    assert broken.status_code == 502
    assert "did not answer" in broken.json["error"]


def test_the_health_check_reads_no_menus(client, fake_reader):
    fake_reader(lambda restaurant: pytest.fail("a menu was read"))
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
        expect(page.locator("#site-summary")).to_contain_text("live from")
        yield page
        browser.close()
    server.shutdown()
    assert page_errors == []


def test_all_restaurants_are_in_the_list_and_on_the_map(page: Page):
    expect(page.locator(".card")).to_have_count(len(RESTAURANTS))
    expect(page.locator(".price-tag")).to_have_count(len(RESTAURANTS))
    broken_card = page.locator(".card", has_text="The Bigs")
    expect(broken_card).to_contain_text("did not answer")


def test_search_finds_dishes_without_special_letters_and_opens_them(page: Page):
    page.fill("#search-box", "jalapeno haveli")
    expect(page.locator(".card")).to_have_count(1)
    page.click(".dish-line")
    expect(page.locator("#menu-view h2")).to_have_text("Haveli Restaurant")
    expect(page.locator(".dish.is-found")).to_contain_text("pie of haveli")
    expect(page.locator(".price-tag.is-selected")).to_have_count(1)
    expect(page.locator(".price-tag.is-pale")).to_have_count(0)
    page.go_back()
    expect(page.locator(".card")).to_have_count(1)


def test_filters_leave_only_cheap_dishes_of_today(page: Page):
    page.select_option("#price-filter", "10")
    page.check("#today-filter")
    working_text_menus = len(RESTAURANTS) - 2
    expect(page.locator(".dish-line")).to_have_text(
        [re.compile("Cheap bowl")] * working_text_menus
    )


def test_menu_text_is_never_used_as_html(page: Page):
    page.click(".card:has-text('Haveli') .card-main")
    expect(page.locator(".dish", has_text="<b>Not bold</b>")).to_be_visible()


def test_a_photo_opens_large_and_closes(page: Page):
    page.click(".card:has-text('Haveli') .card-main")
    page.click(".dish-photo")
    expect(page.locator("#picture-viewer")).to_be_visible()
    page.click("#close-picture")
    expect(page.locator("#picture-viewer")).to_be_hidden()


def test_a_broken_menu_offers_a_link_to_the_website(page: Page):
    page.click(".card:has-text('The Bigs') .card-main")
    expect(page.locator(".empty-note a")).to_have_attribute("href", "https://thebigsgrill.ca/menu/")


def test_a_menu_made_of_pictures_is_shown(page: Page):
    page.click(".card:has-text('YellowBelly') .card-main")
    expect(page.locator(".menu-picture")).to_have_count(1)
