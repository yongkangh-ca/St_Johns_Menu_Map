"""Takes pictures of the website in a hidden Microsoft Edge. Needs the internet for the map.

    uv run python tools/take_pictures.py            the real places, into draft/, to check the look
    uv run python tools/take_pictures.py --readme   invented places, into docs/images/
"""

import sys
import threading
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

PROJECT_FOLDER = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_FOLDER))

from tools.example_places import EXAMPLE_PLACES  # noqa: E402
from tools.start_site import make_server  # noqa: E402

DESKTOP_SIZE = {"width": 1300, "height": 800}
PHONE_SIZE = {"width": 390, "height": 844}
MAP_WAIT_MS = 3_000


def save_picture(page: Page, path: Path) -> None:
    page.wait_for_timeout(MAP_WAIT_MS)
    page.screenshot(path=path)
    print(f"Saved {path}")


def take_readme_picture(page: Page, address: str) -> None:
    page.route("**/places.json", lambda route: route.fulfill(json=EXAMPLE_PLACES))
    page.goto(address)
    page.click(f".pin[title='{EXAMPLE_PLACES[0]['name']}'] .pin-face")
    save_picture(page, PROJECT_FOLDER / "docs" / "images" / "map.png")


def take_draft_pictures(page: Page, address: str) -> None:
    folder = PROJECT_FOLDER / "draft"
    page.goto(address)
    save_picture(page, folder / "start.png")
    page.click(".leaflet-control-zoom-out")
    save_picture(page, folder / "far.png")
    page.fill("#search-box", "sushi")
    save_picture(page, folder / "search.png")
    page.locator("#results .card-name").first.click()
    save_picture(page, folder / "near.png")
    page.set_viewport_size(PHONE_SIZE)
    page.goto(address)
    save_picture(page, folder / "phone.png")


def main() -> None:
    server = make_server(0)  # 0 means: any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport=DESKTOP_SIZE)
        page.on("console", lambda message: message.type == "error" and print("ERROR", message.text))
        page.on("pageerror", lambda error: print("ERROR", error))
        take_pictures = take_readme_picture if "--readme" in sys.argv else take_draft_pictures
        take_pictures(page, f"http://127.0.0.1:{server.server_port}/")
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
