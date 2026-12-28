"""Finds the newest PDF menus on a restaurant's page. The visitor opens them in the browser.

The file names change with each new menu, so we search the page every time.
"""

import re
from pathlib import PurePosixPath
from urllib.parse import unquote, urljoin, urlparse

from bs4 import BeautifulSoup

from menu_map.menu_sources import MenuSource
from menu_map.menu_types import MenuDocument, MenuReadError, MenuSection, clean_text
from menu_map.web_downloader import download_text

# These PDFs stand on the same pages, but are not menus for a visit
NOT_A_MENU = re.compile(r"cater|nutrition|allergen|accessib|special event", re.IGNORECASE)
# Link texts that do not say which menu it is
UNCLEAR_TITLE = re.compile(r"^(download.*|pdf.*|proudly created by.*|)$", re.IGNORECASE)


def read_menu_documents(source: MenuSource) -> list[MenuSection]:
    link_pattern = re.compile(source.reader_settings["link_pattern"], re.IGNORECASE)
    page = BeautifulSoup(download_text(source.menu_url), "html.parser")
    documents: dict[str, MenuDocument] = {}
    titles = set()
    for link in page.find_all("a", href=link_pattern):
        address = urljoin(source.menu_url, link["href"])
        title = clean_text(link.get_text(" "))
        if NOT_A_MENU.search(f"{title} {address}"):
            continue
        if UNCLEAR_TITLE.match(title):
            title = _title_from_file_name(address)
        # Pages repeat their links in the menu for phones, sometimes with an older file
        if address not in documents and title not in titles:
            documents[address] = MenuDocument(title, address)
            titles.add(title)
    if not documents:
        raise MenuReadError("The restaurant's website changed, and we cannot find its menu.")
    return [MenuSection(name="Menu files", documents=list(documents.values()))]


def _title_from_file_name(address: str) -> str:
    """"Keiths_Menu_25.pdf" becomes "Keiths Menu 25". Names made of random signs become "Menu"."""
    file_name = PurePosixPath(unquote(urlparse(address).path)).stem
    words = re.sub(r"[_-]+", " ", file_name).strip()
    return words[:1].upper() + words[1:] if re.search(r"menu", words, re.IGNORECASE) else "Menu"
