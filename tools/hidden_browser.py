"""Opens the website in a hidden Microsoft Edge. The tests, take_pictures.py and measure_phone.py use it."""

import threading
from collections.abc import Iterator
from contextlib import contextmanager

from playwright.sync_api import Page, sync_playwright

from tools.start_site import make_server

# The server then takes any free port, so it never meets a copy that the user has open
ANY_FREE_PORT = 0


@contextmanager
def open_browser_page(**page_options) -> Iterator[Page]:
    """Give a page where "/" is the website. Fails at the end if the page's own code had an error."""
    server = make_server(ANY_FREE_PORT)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    page_errors: list[str] = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="msedge", headless=True)
            page = browser.new_page(base_url=f"http://127.0.0.1:{server.server_port}", **page_options)
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            yield page
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    if page_errors:
        raise RuntimeError(f"The page had errors: {page_errors}")
