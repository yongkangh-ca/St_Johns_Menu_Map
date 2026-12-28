"""Takes the pictures for README.md, with invented places, dishes and drawings.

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
from menu_map.menu_sources import MENU_SOURCES_BY_ID, MenuSource  # noqa: E402
from menu_map.menu_store import READERS  # noqa: E402
from menu_map.menu_types import Dish, MenuSection  # noqa: E402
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


def invent_place(name: str, group: str, cuisine: str, latitude: float, longitude: float, menu_id: str = "") -> dict:
    return {
        "id": name.lower().replace(" ", "-"), "name": name, "group": group, "cuisines": [cuisine],
        "latitude": latitude, "longitude": longitude, "address": "1 Example Street",
        "phone": "+1-709-555-0100", "openingHours": "Mo-Sa 11:00-21:00; Su off",
        "website": "https://example.com/", "isChain": False, "menuId": menu_id,
    }


PLACES = [
    invent_place("Example Chowder House", "restaurant", "seafood", 47.5655, -52.7075, "chowder"),
    invent_place("Sample Fish Shop", "fast-food", "fish_and_chips", 47.5745, -52.7235, "fish"),
    invent_place("Test Kitchen Pizza", "restaurant", "pizza", 47.5535, -52.7440, "pizza"),
    invent_place("Placeholder Cafe", "cafe", "coffee_shop", 47.5835, -52.7050),
    invent_place("Imaginary Sushi", "restaurant", "sushi", 47.5600, -52.7280),
    invent_place("Pretend Burgers", "fast-food", "burger", 47.5705, -52.7400),
    invent_place("Mock Tacos", "restaurant", "mexican", 47.5630, -52.7150),
    invent_place("Dummy Curry", "restaurant", "indian", 47.5780, -52.7330),
    invent_place("Invented Pub", "bar", "pub", 47.5590, -52.7130),
    invent_place("Made Up Donuts", "sweets", "donut", 47.5505, -52.7255),
    invent_place("Fictional Noodles", "restaurant", "noodle", 47.5820, -52.7200),
]
MAIN_DISHES = {
    "chowder": [
        Dish("Harbour chowder", "$13.50", 13.5, "Cod, potato, corn and cream", SOUP),
        Dish("Fish cakes", "$15.00", 15.0, "Three cakes with green salad", FISH),
    ],
    "fish": [Dish("Fish and chips", "$16.50", 16.5, "Two pieces", FISH)],
    "pizza": [Dish("Pepperoni pizza", "$19.00", 19.0, "Twelve inches", PIZZA)],
}
MENU_SOURCES = {
    menu_id: MenuSource(menu_id, "https://example.com/menu", "example", ()) for menu_id in MAIN_DISHES
}


def read_invented_menu(source: MenuSource) -> list[MenuSection]:
    # The map shows the first picture of a menu, so only the soup restaurant gets the soup
    lunch_picture = SOUP if source.id == "chowder" else ""
    lunch = MenuSection(
        name="Lunch special",
        dishes=[Dish("Soup of the Day", "$9.00", 9.0, "Served with warm bread", lunch_picture)],
        is_special=True,
        serving_times=ServingTimes(start_minute=ELEVEN_AM, end_minute=THREE_PM),
    )
    return [lunch, MenuSection("Main dishes", MAIN_DISHES[source.id])]


def main() -> None:
    READERS["example"] = read_invented_menu
    website.PLACES[:] = PLACES
    MENU_SOURCES_BY_ID.clear()
    MENU_SOURCES_BY_ID.update(MENU_SOURCES)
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
