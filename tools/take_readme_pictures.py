"""Takes the pictures for README.md, with invented restaurants, dishes and drawings.

    uv run python tools/take_readme_pictures.py

Invented, because the real food photos belong to the restaurants and must not be in our
repository. Needs the internet for the map. Saves into docs/images/.
"""

import sys
import threading
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

PROJECT_FOLDER = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_FOLDER))

import app as website  # noqa: E402
from menu_map.menu_store import READERS  # noqa: E402
from menu_map.menu_types import Dish, MenuSection  # noqa: E402
from menu_map.restaurants import Restaurant  # noqa: E402
from menu_map.serving_times import ServingTimes  # noqa: E402

PICTURE_FOLDER = PROJECT_FOLDER / "docs" / "images"
WINDOW_SIZE = {"width": 1300, "height": 800}
MAP_WAIT_MS = 4_000
ELEVEN_AM, THREE_PM = 11 * 60, 15 * 60


def draw(background: str, shapes: str) -> str:
    """Make a small drawing that works as a picture address."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 100">'
        f'<rect width="120" height="100" fill="{background}"/>{shapes}</svg>'
    )
    return "data:image/svg+xml," + quote(svg)


SOUP = draw(
    "#cfe0e3",
    '<path d="M22 46h76c0 24-16 38-38 38S22 70 22 46z" fill="#16343d"/>'
    '<ellipse cx="60" cy="46" rx="38" ry="12" fill="#e58a3c"/>'
    '<circle cx="50" cy="45" r="4" fill="#5f8f4e"/><circle cx="68" cy="48" r="4" fill="#5f8f4e"/>',
)
FISH = draw(
    "#f7e3b0",
    '<ellipse cx="60" cy="56" rx="50" ry="32" fill="#fff"/>'
    '<path d="M24 54c12-20 40-20 54 0l14-11v24L78 56c-14 18-42 18-54-2z" fill="#d18b2f"/>'
    '<circle cx="36" cy="51" r="3" fill="#16343d"/>',
)
PIZZA = draw(
    "#dbe6d3",
    '<circle cx="60" cy="50" r="40" fill="#cf9242"/><circle cx="60" cy="50" r="34" fill="#f4d06a"/>'
    '<g fill="#b23a26"><circle cx="48" cy="38" r="7"/><circle cx="75" cy="44" r="7"/>'
    '<circle cx="56" cy="65" r="7"/></g>',
)


def invent_restaurant(name: str, kind: str, address: str, latitude: float, longitude: float) -> Restaurant:
    return Restaurant(
        id=name.lower().replace(" ", "-"),
        name=name,
        kind_of_food=kind,
        address=address,
        latitude=latitude,
        longitude=longitude,
        website="https://example.com/",
        menu_url="https://example.com/menu",
        reader="example",
    )


RESTAURANTS = [
    invent_restaurant("Example Chowder House", "Soup, seafood", "1 Example Street", 47.5655, -52.7075),
    invent_restaurant("Sample Fish Shop", "Fish and chips", "2 Example Street", 47.5745, -52.7235),
    invent_restaurant("Test Kitchen Pizza", "Pizza", "3 Example Street", 47.5535, -52.7440),
    invent_restaurant("Placeholder Cafe", "Cafe, brunch", "4 Example Street", 47.5860, -52.7050),
]
MAIN_DISHES = {
    "example-chowder-house": [
        Dish("Harbour chowder", "$13.50", 13.5, "Cod, potato, corn and cream", SOUP),
        Dish("Fish cakes", "$15.00", 15.0, "Three cakes with green salad", FISH),
    ],
    "sample-fish-shop": [Dish("Fish and chips", "$16.50", 16.5, "Two pieces", FISH)],
    "test-kitchen-pizza": [Dish("Pepperoni pizza", "$19.00", 19.0, "Twelve inches", PIZZA)],
    "placeholder-cafe": [Dish("Tomato soup", "$9.50", 9.5, "With toast", SOUP)],
}


def read_invented_menu(restaurant: Restaurant) -> list[MenuSection]:
    # The list shows the first picture of a menu, so only the soup restaurant gets the soup
    lunch_picture = SOUP if restaurant is RESTAURANTS[0] else ""
    lunch = MenuSection(
        name="Lunch special",
        dishes=[Dish("Soup of the Day", "$9.00", 9.0, "Served with warm bread", lunch_picture)],
        is_special=True,
        serving_times=ServingTimes(start_minute=ELEVEN_AM, end_minute=THREE_PM),
    )
    return [lunch, MenuSection("Main dishes", MAIN_DISHES[restaurant.id])]


def main() -> None:
    READERS["example"] = read_invented_menu
    website.RESTAURANTS[:] = RESTAURANTS
    website.RESTAURANTS_BY_ID.clear()
    website.RESTAURANTS_BY_ID.update({restaurant.id: restaurant for restaurant in RESTAURANTS})
    # Port 0 means: any free port
    server = make_server("127.0.0.1", 0, website.app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    address = f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport=WINDOW_SIZE)
        page.goto(address)
        page.wait_for_timeout(MAP_WAIT_MS)
        page.screenshot(path=PICTURE_FOLDER / "map.png")
        page.goto(address + "#example-chowder-house")
        page.wait_for_timeout(MAP_WAIT_MS)
        page.screenshot(path=PICTURE_FOLDER / "menu.png")
        browser.close()
    server.shutdown()
    print(f"Saved map.png and menu.png in {PICTURE_FOLDER}")


if __name__ == "__main__":
    main()
