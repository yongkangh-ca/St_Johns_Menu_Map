"""Shows the website on this computer: uv run python tools/start_site.py

The page loads its places with JavaScript, which browsers do not allow for a file opened with a
double-click. So a small web server is needed. The tests use the same server.
"""

import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE_FOLDER = Path(__file__).parent.parent / "site"
LOCAL_PORT = 5090


class SiteFiles(SimpleHTTPRequestHandler):
    # Some Windows computers call .js files plain text, and then browsers refuse to run them
    extensions_map = SimpleHTTPRequestHandler.extensions_map | {".js": "text/javascript"}

    def log_message(self, *_args) -> None:
        """Say nothing: one line for each file helps nobody."""


def make_server(port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), partial(SiteFiles, directory=SITE_FOLDER))


def main() -> None:
    server = make_server(LOCAL_PORT)
    address = f"http://127.0.0.1:{LOCAL_PORT}/"
    print(f"The map is open at {address}\nClose this window to stop it.")
    webbrowser.open(address)
    server.serve_forever()


if __name__ == "__main__":
    main()
