"""The shapes that all readers fill in, so the web page can show every menu the same way.

A menu is a list of MenuSection. Each section has dishes, pictures of a printed menu, or PDF files.
Also here: small helpers that turn website text into clean names and prices.
"""

import html
import re
from dataclasses import dataclass, field

from menu_map.serving_times import ServingTimes

# Dearer things on these sites are catering orders and test entries, not a meal
HIGHEST_DISH_PRICE = 200.0


class MenuReadError(Exception):
    """A menu could not be read. The message is shown to the visitor."""


@dataclass
class Dish:
    name: str
    price_text: str = ""  # as the restaurant writes it, for example "small $9.54, large $16.99"
    lowest_price: float | None = None  # for sorting and filtering
    description: str = ""
    image_url: str = ""
    is_sold_out: bool = False


@dataclass
class MenuDocument:
    """A PDF file with a menu."""

    title: str
    url: str


@dataclass
class MenuSection:
    name: str
    dishes: list[Dish] = field(default_factory=list)
    # Pictures of a printed menu, for restaurants that do not write their menu as text
    menu_picture_urls: list[str] = field(default_factory=list)
    documents: list[MenuDocument] = field(default_factory=list)
    # Photos of the food in this section, when the site does not say which dish they show
    photo_urls: list[str] = field(default_factory=list)
    is_special: bool = False
    # None means: the restaurant does not say when it serves this
    serving_times: ServingTimes | None = None


def clean_text(text_with_html: str | None) -> str:
    """Remove HTML tags and extra spaces."""
    without_tags = re.sub(r"<[^>]+>", " ", text_with_html or "")
    return re.sub(r"\s+", " ", html.unescape(without_tags)).strip()


def format_price(price: float) -> str:
    return f"${price:.2f}"


def write_quarter_dollars(price_text: str) -> str:
    """Some menus write "$18 3/4" for $18.75."""
    cents_by_fraction = {"1/4": "25", "1/2": "50", "3/4": "75"}
    return re.sub(
        r"(\d+) ([13]/[24])\b", lambda found: f"{found[1]}.{cents_by_fraction[found[2]]}", price_text
    )


def find_prices(text: str) -> list[float]:
    """Find all prices in a text, with or without a dollar sign: "sm 9.54 | Lrg 16.99"."""
    price_texts = re.findall(r"\$\s?(\d+(?:\.\d{1,2})?)|(?<![\d.])(\d{1,3}\.\d{1,2})(?![\d.])", text)
    return [float(with_dollar or without_dollar) for with_dollar, without_dollar in price_texts]


def is_dish_of_the_day(dish: Dish) -> bool:
    """For example "Soup of the Day": the kitchen picks it each day, so the site cannot name it."""
    words = r"\bof the day\b|\bchef's pick\b"
    return re.search(words, f"{dish.name} {dish.description}", re.IGNORECASE) is not None


def is_special_name(section_name: str) -> bool:
    """Is this section a special offer or a dish of the day, going by its name?"""
    special_words = r"\b(specials?|of the day|today|daily|promotion|buy one get one)\b"
    # "Special Roll" is a kind of sushi, not an offer
    if re.search(r"\bspecial rolls?\b", section_name, re.IGNORECASE):
        return False
    return re.search(special_words, section_name, re.IGNORECASE) is not None
