"""Takes pictures of the running website in a hidden Microsoft Edge, to check how it looks.

    uv run python app.py                                    (in another window)
    uv run python tools/take_screenshots.py http://127.0.0.1:5090/ draft

Saves pictures of the list, the map from far and near, the search, two places and the phone page
in the given folder, and prints page errors.
"""

import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

DESKTOP_SIZE = {"width": 1400, "height": 860}
PHONE_SIZE = {"width": 390, "height": 844}
MENUS_TIMEOUT_MS = 60_000
PICTURES_WAIT_MS = 3_500


def wait_for_menus(page: Page) -> None:
    # Not wait_for_function: it uses eval, which the page's safety rules (CSP) forbid
    page.locator("#site-summary", has_text="read live from").wait_for(timeout=MENUS_TIMEOUT_MS)


def main() -> None:
    address, folder = sys.argv[1], Path(sys.argv[2])
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport=DESKTOP_SIZE)
        page.on("console", lambda message: message.type == "error" and print("ERROR", message.text))
        page.on("pageerror", lambda error: print("ERROR", error))

        def save_picture(name: str) -> None:
            page.wait_for_timeout(PICTURES_WAIT_MS)
            page.screenshot(path=folder / f"{name}.png")

        page.goto(address)
        wait_for_menus(page)
        save_picture("list")
        page.locator(".leaflet-control-zoom-out").click()
        save_picture("far")
        page.fill("#search-box", "poutine")
        save_picture("search")
        page.goto(address + "#rj-pinoy-yum")
        save_picture("menu")
        page.locator(".back-button").click()
        page.fill("#search-box", "")
        page.goto(address + "#erins-pub")
        save_picture("no-menu")
        page.locator(".leaflet-control-zoom-in").click()
        save_picture("near")
        page.set_viewport_size(PHONE_SIZE)
        page.goto(address)
        save_picture("phone")
        browser.close()


if __name__ == "__main__":
    main()
