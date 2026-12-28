"""Downloads pages from restaurant websites. All readers use this, so politeness lives in one place."""

import requests

from menu_map.menu_types import MenuReadError

# We say honestly that we are a program, and do not pretend to be a browser
USER_AGENT = "StJohnsMenuMap/1.0 (reads public restaurant menus)"
TIMEOUT_SECONDS = 20


def download_text(url: str) -> str:
    response = _download(url)
    # Without this, requests guesses an old encoding for pages that do not name one
    response.encoding = "utf-8"
    return response.text


def download_json(url: str) -> dict:
    try:
        return _download(url).json()
    except ValueError as error:
        raise MenuReadError("The restaurant's menu service sent an answer we cannot read.") from error


def _download(url: str) -> requests.Response:
    try:
        response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        return response
    except requests.RequestException as error:
        raise MenuReadError("The restaurant's website did not answer.") from error
