"""Reads any page where every dish is a box ("card") of its own.

The CSS selectors in `reader_settings` say where things are:
  card            one dish (needed)
  name            the dish's name, inside the card (needed)
  price, description, image   inside the card
  section_title   a heading above the cards that follow it
  card_section    or: the section's name, written inside each card
  section_photo   a photo that belongs to the whole section
"""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from menu_map.menu_sources import MenuSource
from menu_map.menu_types import (
    Dish,
    MenuReadError,
    MenuSection,
    clean_text,
    find_prices,
    is_special_name,
    write_quarter_dollars,
)
from menu_map.web_downloader import download_text

NAME_FOR_NO_SECTION = "Menu"


def read_dish_cards(source: MenuSource) -> list[MenuSection]:
    selectors = source.reader_settings
    page = BeautifulSoup(download_text(source.menu_url), "html.parser")
    # select() returns the parts in the order of the page, so each card follows its heading
    wanted_parts = [
        selectors[name] for name in ("section_title", "section_photo", "card") if name in selectors
    ]
    titles = _find_all(page, selectors, "section_title")
    photos = _find_all(page, selectors, "section_photo")
    sections: dict[str, MenuSection] = {}
    section_name = NAME_FOR_NO_SECTION
    for part in page.select(", ".join(wanted_parts)):
        if id(part) in titles:
            section_name = clean_text(part.get_text(" "))
        elif id(part) in photos:
            _get_section(sections, section_name).photo_urls.append(_find_address(part, source.menu_url))
        else:
            name = _text_of(part, selectors.get("card_section")) or section_name
            _add_dish(_get_section(sections, name), _read_card(part, source))
    filled_sections = [section for section in sections.values() if section.dishes]
    if not filled_sections:
        raise MenuReadError("The restaurant's website changed, and we cannot read its menu.")
    return filled_sections


def _find_all(page: BeautifulSoup, selectors: dict, name: str) -> set[int]:
    # Two equal tags count as the same in BeautifulSoup, so compare their ids
    return {id(part) for part in page.select(selectors[name])} if name in selectors else set()


def _get_section(sections: dict[str, MenuSection], name: str) -> MenuSection:
    return sections.setdefault(name, MenuSection(name=name, is_special=is_special_name(name)))


def _add_dish(section: MenuSection, dish: Dish) -> None:
    # Pages often repeat a dish for phones, or in a second list
    if dish.name and all((dish.name, dish.price_text) != (old.name, old.price_text) for old in section.dishes):
        section.dishes.append(dish)


def _read_card(card: Tag, source: MenuSource) -> Dish:
    selectors = source.reader_settings
    price_text = write_quarter_dollars(_text_of(card, selectors.get("price")))
    image = card.select_one(selectors["image"]) if "image" in selectors else None
    return Dish(
        name=_text_of(card, selectors["name"]),
        price_text=price_text,
        lowest_price=min(find_prices(price_text), default=None),
        description=_text_of(card, selectors.get("description")),
        image_url=_find_address(image, source.menu_url) if image else "",
    )


def _find_address(image: Tag, page_url: str) -> str:
    """An <img>, or a box with its picture in style="background-image:url(...)"."""
    in_style = re.search(r"url\([\"']?(.+?)[\"']?\)", image.get("style", ""))
    address = in_style.group(1) if in_style else image.get("data-src") or image.get("src", "")
    return urljoin(page_url, address) if address else ""


def _text_of(box: Tag, css_selector: str | None) -> str:
    found = box.select_one(css_selector) if css_selector else None
    return clean_text(found.get_text(" ")) if found else ""
