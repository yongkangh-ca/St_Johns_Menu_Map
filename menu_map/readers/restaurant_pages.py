"""Reads restaurants that write their menu straight into their own web page.

Every site is built differently, so each one has its own small function. When a restaurant
redesigns its site, its function finds no dishes and raises an error, instead of showing an
empty menu.
"""

import re
from urllib.parse import unquote_plus

from bs4 import BeautifulSoup, Tag

from menu_map.menu_types import (
    Dish,
    MenuReadError,
    MenuSection,
    clean_text,
    find_prices,
    format_price,
    is_special_name,
)
from menu_map.menu_sources import MenuSource
from menu_map.serving_times import read_days_from_text, read_hours_from_text
from menu_map.web_downloader import download_text

# Squarespace makes a smaller copy of a picture when the address asks for a width
SMALL_SQUARESPACE_PICTURE = "?format=500w"


def read_sprout(source: MenuSource) -> list[MenuSection]:
    """<h2> is a section, <h4> a dish. The next <p> has the price, then the description."""
    page = _download_page(source.menu_url)
    sections: list[MenuSection] = []
    for heading in page.find_all(["h2", "h4"]):
        name = clean_text(heading.get_text(" "))
        if heading.name == "h2":
            sections.append(MenuSection(name=name, is_special=is_special_name(name)))
            continue
        paragraph = heading.find_next_sibling()
        if not sections or paragraph is None or paragraph.name != "p":
            continue
        price_line, _, description = paragraph.get_text("\n", strip=True).partition("\n")
        prices = find_prices(price_line)
        if not prices:
            continue
        # Some dishes have the description in a paragraph of its own
        following = paragraph.find_next_sibling()
        if not description and following is not None and following.name == "p":
            description = following.get_text(" ")
        sections[-1].dishes.append(
            Dish(
                name=name,
                price_text=_write_sprout_price(price_line),
                lowest_price=min(prices),
                description=clean_text(description),
            )
        )
    return _keep_filled_sections(sections)


def _write_sprout_price(price_line: str) -> str:
    """Turn "sm 9.54 | Lrg 16.99" into "small $9.54, large $16.99"."""
    with_dollars = re.sub(
        r"\$?(\d+(?:\.\d+)?)",
        lambda found: format_price(float(found.group(1))),
        clean_text(price_line),
    )
    with_full_words = re.sub(r"\bsm\b", "small", with_dollars, flags=re.IGNORECASE)
    with_full_words = re.sub(r"\blrg\b", "large", with_full_words, flags=re.IGNORECASE)
    return with_full_words.replace(" |", ",")


def read_ches(source: MenuSource) -> list[MenuSection]:
    """Reads the lines of the page from top to bottom.

    <h1> is a section and <h4> a kind of dish. A price is on the dish's own line
    ("Small Rings - $5.99"), or alone on a line below the dish's <h4> name.
    """
    page = _download_page(source.menu_url)
    sections: list[MenuSection] = []
    dish_heading = ""
    plain_lines: list[str] = []
    for line in page.select("[data-sqsp-text-block-content] > *"):
        text = clean_text(line.get_text(""))
        if line.name == "h1":
            sections.append(MenuSection(name=text, is_special=is_special_name(text)))
            dish_heading, plain_lines = "", []
        elif line.name == "h4":
            dish_heading, plain_lines = text, []
        elif "$" in text and sections:
            name = re.sub(r"[\s-]*\$.*", "", text)
            sections[-1].dishes.append(
                Dish(
                    name=name or dish_heading,
                    price_text=text[text.index("$"):],
                    lowest_price=min(find_prices(text), default=None),
                    description=_describe_ches_dish(name, dish_heading, plain_lines),
                )
            )
        elif text:
            plain_lines.append(text)
    sections = _keep_filled_sections(sections)
    # The photos stand beside the dishes on the page, but nothing says which dish they show
    sections[0].photo_urls = _find_ches_photos(page)
    return sections


def _describe_ches_dish(name: str, dish_heading: str, plain_lines: list[str]) -> str:
    if not name:
        return " ".join(plain_lines)
    # "6 PCS" alone means nothing, so add the heading "Pub style wings"
    return dish_heading.capitalize()


def _find_ches_photos(page: BeautifulSoup) -> list[str]:
    addresses = [image.get("data-src", "") for image in page.find_all("img")]
    is_logo = re.compile(r"Square\.png|Graphics", re.IGNORECASE)
    photos = [address for address in addresses if address and not is_logo.search(address)]
    return [address + SMALL_SQUARESPACE_PICTURE for address in dict.fromkeys(photos)]


# The parts of RJ Pinoy Yum's menu, each on a page of its own
RJ_PINOY_PAGES = {
    "Appetizers": "appetizer-menu",
    "Steam buns": "steam-buns-menu",
    "Soups": "soups-menu",
    "Pinoy combos": "combos-menu",
    "Filipino noodles": "filipino-noodles-menu",
    "Beef": "beef-dishes-menu",
    "Chicken": "chicken-dishes-menu",
    "Pork": "pork-dishes-menu",
    "Seafood": "seafood-dishes-menu",
    "Vegetables": "vegetable-dishes-menu",
    "Rice": "rice-menu",
    "To share": "pinoy-salo-salo-menu",
    "Kids": "kids-meal-menu",
    "Desserts": "desserts-menu",
    "Milkshakes": "milkshakes-menu",
}


def read_rj_pinoy(source: MenuSource) -> list[MenuSection]:
    sections = []
    for name, page_name in RJ_PINOY_PAGES.items():
        try:
            page = _download_page(source.menu_url.replace("/menu", f"/{page_name}"))
        except MenuReadError:
            # One missing page must not hide all the others
            continue
        sections.append(MenuSection(name=name, dishes=_read_rj_pinoy_page(page)))
    return _keep_filled_sections(sections)


def _read_rj_pinoy_page(page: BeautifulSoup) -> list[Dish]:
    """A line "Onion rings - $8.39" is a dish, and the line below it is its description.

    A photo's file name is the name of its dish: "Onion+Rings.jpg".
    """
    photos = {}
    for image in page.find_all("img", attrs={"data-src": True}):
        file_name = unquote_plus(image["data-src"].rsplit("/", 1)[-1]).rsplit(".", 1)[0]
        photos[_letters_only(file_name)] = image["data-src"] + SMALL_SQUARESPACE_PICTURE
    dishes: list[Dish] = []
    for line in page.select(".sqs-html-content > *"):
        text = clean_text(line.get_text(""))
        found = re.fullmatch(r"(.+?)[\s\u2013\u2014-]*(\$\d.*)", text)
        if found:
            name, price_text = found.groups()
            dishes.append(
                Dish(
                    name=name[:1].upper() + name[1:],
                    price_text=price_text,
                    lowest_price=min(find_prices(price_text)),
                    image_url=photos.get(_letters_only(name), ""),
                )
            )
        elif dishes and not dishes[-1].description:
            dishes[-1].description = text
    return dishes


def _letters_only(text: str) -> str:
    return re.sub(r"[^a-z]", "", text.lower())


def read_bigs(source: MenuSource) -> list[MenuSection]:
    """Each section is a <ul class="dishcat">. Links like "#burgers" hold the section names."""
    page = _download_page(source.menu_url)
    sections = []
    for dish_list in page.select("ul.dishcat"):
        section_id = dish_list["id"]
        name_link = page.select_one(f'a[href="#{section_id}"]')
        name = clean_text(name_link.get_text()) if name_link else section_id
        dishes = []
        for box in dish_list.select("div.dish"):
            price_text = _text_of(box, ".price")
            dishes.append(
                Dish(
                    name=_text_of(box, ".title"),
                    price_text=price_text,
                    lowest_price=min(find_prices(price_text), default=None),
                    description=_text_of(box, ".desc"),
                )
            )
        photos = [image["src"] for image in page.select(f"#slides-{section_id} img")]
        sections.append(MenuSection(name=name[:1].upper() + name[1:], dishes=dishes, photo_urls=photos))
    return _keep_filled_sections(sections)


def read_piatto(source: MenuSource) -> list[MenuSection]:
    """The lunch special is on a page of its own, so this reads two pages."""
    page = _download_page(source.menu_url)
    sections = []
    for section_box in page.select(".menu-section"):
        name = _text_of(section_box, ".menu-section-title")
        dishes = []
        for box in section_box.select(".menu-item"):
            # The page has every price twice: above the dish and below it
            price_text = _text_of(box, ".menu-item-price-top").replace("$ ", "$")
            dishes.append(
                Dish(
                    name=_text_of(box, ".menu-item-title"),
                    price_text=price_text,
                    lowest_price=min(find_prices(price_text), default=None),
                    description=_text_of(box, ".menu-item-description"),
                )
            )
        sections.append(MenuSection(name=name, dishes=dishes, is_special=is_special_name(name)))
    sections = _keep_filled_sections(sections)
    try:
        lunch_special = _read_piatto_lunch_special(source.reader_settings["specials_url"])
    except MenuReadError:
        # The full menu is still useful without the special
        lunch_special = None
    return [lunch_special, *sections] if lunch_special else sections


def _read_piatto_lunch_special(specials_url: str) -> MenuSection | None:
    page_text = clean_text(_download_page(specials_url).get_text(" "))
    offer = re.search(r"\$(\d+) LUNCH SPECIAL\s+(.{10,300}?available\s+from.{10,40}?pm)", page_text)
    if not offer:
        return None
    price, description = offer.groups()
    return MenuSection(
        name="Lunch special",
        dishes=[
            Dish(
                name="Lunch special",
                price_text=f"${price}",
                lowest_price=float(price),
                description=description,
            )
        ],
        is_special=True,
        serving_times=read_hours_from_text(description),
    )


def read_pizza_house(source: MenuSource) -> list[MenuSection]:
    """The page of specials. A title like "(MONDAY TO WEDNESDAY)" tells the days."""
    page = _download_page(source.menu_url)
    sections = []
    for menu_box in page.select(".erm_menu"):
        name = _text_of(menu_box, ".erm_title")
        dishes = []
        for box in menu_box.select("li.erm_product"):
            price_text = _text_of(box, ".erm_product_price .price")
            image = box.select_one("img.erm_product_image")
            dishes.append(
                Dish(
                    name=_text_of(box, ".erm_product_title"),
                    price_text=price_text if price_text.startswith("$") else f"${price_text}",
                    lowest_price=min(find_prices(price_text), default=None),
                    description=_text_of(box, ".erm_product_desc"),
                    image_url=image["src"] if image else "",
                )
            )
        times = read_days_from_text(name)
        sections.append(MenuSection(name=name, dishes=dishes, is_special=True, serving_times=times))
    return _keep_filled_sections(sections)


def _download_page(url: str) -> BeautifulSoup:
    return BeautifulSoup(download_text(url), "html.parser")


def _text_of(box: Tag, css_selector: str) -> str:
    found = box.select_one(css_selector)
    return clean_text(found.get_text(" ")) if found else ""


def _keep_filled_sections(sections: list[MenuSection]) -> list[MenuSection]:
    """Drop dishes without a price and sections without dishes."""
    for section in sections:
        section.dishes = [dish for dish in section.dishes if dish.name and dish.lowest_price]
    filled_sections = [section for section in sections if section.dishes]
    if not filled_sections:
        raise MenuReadError("The restaurant's website changed, and we cannot read its menu.")
    return filled_sections
