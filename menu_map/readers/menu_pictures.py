"""Finds the pictures of a printed menu, for restaurants that publish no menu text.

The restaurant changes the picture's file name with each new menu, so we search the page for it
every time instead of saving its address.
"""

import re

from bs4 import BeautifulSoup

from menu_map.menu_types import MenuReadError, MenuSection
from menu_map.menu_sources import MenuSource
from menu_map.web_downloader import download_text


def read_menu_pictures(source: MenuSource) -> list[MenuSection]:
    """A menu picture is an <img> or a link whose file name or description matches `picture_pattern`."""
    pattern = re.compile(source.reader_settings["picture_pattern"], re.IGNORECASE)
    page = BeautifulSoup(download_text(source.menu_url), "html.parser")
    picture_urls = []
    # Some pages show the picture itself, others only link to it
    for image in page.select("img, a[href*='.jpg'], a[href*='.png']"):
        address = image.get("src") or image.get("data-src") or image.get("href", "")
        if pattern.search(address) or pattern.search(image.get("alt", "")):
            full_size_address = _remove_wix_resizing(address)
            if full_size_address not in picture_urls:
                picture_urls.append(full_size_address)
    if not picture_urls:
        raise MenuReadError("The restaurant's website changed, and we cannot find its menu.")
    return [MenuSection(name="Printed menu", menu_picture_urls=picture_urls)]


def _remove_wix_resizing(address: str) -> str:
    """Wix pages ask for a small blurry picture first: ".../menu.jpg/v1/fill/w_123,blur_2/..."."""
    return address.split("/v1/fill/")[0]
