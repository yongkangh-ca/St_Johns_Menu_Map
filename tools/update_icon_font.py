"""Downloads the icon font again, with only the icons that site/js/place_icons.js uses.

    uv run python tools/update_icon_font.py

Run it after you add an icon. Find the icons and their codes at https://fonts.google.com/icons
(Material Symbols, Rounded). Needs the internet. tests/test_icon_font.py checks the result.
"""

import re
from io import BytesIO
from pathlib import Path

import requests
from fontTools.ttLib import TTFont

SITE_FOLDER = Path(__file__).parent.parent / "site"
ICON_LIST = SITE_FOLDER / "js" / "place_icons.js"
FONT_FILE = SITE_FOLDER / "vendor" / "fonts" / "food-icons.woff2"
FONT_SERVICE = "https://fonts.googleapis.com/css2"
# opsz: drawn for this size in pixels. FILL 1: solid icons, which are easier to see when small.
FONT_STYLE = "Material Symbols Rounded:opsz,wght,FILL,GRAD@24,500,1,0"
# Google sends the small WOFF2 format only to browsers it knows
BROWSER_NAME = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)
TIMEOUT_SECONDS = 30


def read_used_letters() -> set[str]:
    """The icons are written as codes such as \\ue552 (one letter of the font)."""
    codes = re.findall(r'"\\u([0-9a-f]{4})"', ICON_LIST.read_text(encoding="utf-8"))
    return {chr(int(code, 16)) for code in codes}


def find_missing_letters(font_bytes: bytes) -> set[str]:
    letters_in_font = {chr(code) for code in TTFont(BytesIO(font_bytes)).getBestCmap()}
    return read_used_letters() - letters_in_font


def download(address: str, **options) -> requests.Response:
    response = requests.get(address, headers={"User-Agent": BROWSER_NAME}, timeout=TIMEOUT_SECONDS, **options)
    response.raise_for_status()
    return response


def main() -> None:
    letters = "".join(sorted(read_used_letters()))
    style_sheet = download(FONT_SERVICE, params={"family": FONT_STYLE, "text": letters}).text
    font_address = re.search(r"url\((https://[^)]+)\)", style_sheet)[1]
    font_bytes = download(font_address).content
    missing = find_missing_letters(font_bytes)
    if missing:
        codes = ", ".join(f"{ord(letter):x}" for letter in sorted(missing))
        raise SystemExit(f"The font has no icon for {codes}. Nothing was saved. Correct {ICON_LIST.name}.")
    FONT_FILE.write_bytes(font_bytes)
    print(f"Saved {len(letters)} icons, {len(font_bytes)} bytes, in {FONT_FILE}")


if __name__ == "__main__":
    main()
