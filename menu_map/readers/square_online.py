"""Reads menus from Square Online, the web shop system of Rocket Bakery and Haveli.

The shop page loads its products as JSON, up to 100 for each page.
"""

from menu_map.menu_types import (
    HIGHEST_DISH_PRICE,
    Dish,
    MenuReadError,
    MenuSection,
    clean_text,
    is_special_name,
)
from menu_map.restaurants import Restaurant
from menu_map.web_downloader import download_json

PRODUCTS_URL = (
    "https://cdn5.editmysite.com/app/store/api/v28/editor/users/{user_id}/sites/{site_id}/products"
    "?page={page}&per_page=100&visibilities[]=visible&include=images,category"
)
# Stops a wrong answer from making us download forever. The biggest shop today has 2 pages.
MOST_PAGES = 6
IMAGE_WIDTH = "320"
NAME_FOR_NO_CATEGORY = "Other"


def read_square_online(restaurant: Restaurant) -> list[MenuSection]:
    settings = restaurant.reader_settings
    hidden_categories = settings.get("hidden_categories", [])
    dishes_by_category: dict[str, list[Dish]] = {}
    for product in _download_products(settings):
        category_name = _category_name(product)
        price = (product.get("price") or {}).get("low") or 0
        if category_name in hidden_categories or not 0 < price <= HIGHEST_DISH_PRICE:
            continue
        dishes_by_category.setdefault(category_name, []).append(_read_dish(product))

    sections = [
        MenuSection(name=name, dishes=dishes, is_special=is_special_name(name))
        for name, dishes in dishes_by_category.items()
    ]
    # Products without a category go last: sorted() keeps the order of all others
    return sorted(sections, key=lambda section: section.name == NAME_FOR_NO_CATEGORY)


def _download_products(settings: dict) -> list[dict]:
    products = []
    for page in range(1, MOST_PAGES + 1):
        answer = download_json(
            PRODUCTS_URL.format(user_id=settings["user_id"], site_id=settings["site_id"], page=page)
        )
        if "data" not in answer:
            raise MenuReadError("The restaurant's web shop is not available right now.")
        products += answer["data"]
        if page >= answer["meta"]["pagination"]["total_pages"]:
            break
    return products


def _category_name(product: dict) -> str:
    category = (product.get("category") or {}).get("data") or {}
    return clean_text(category.get("name")) or NAME_FOR_NO_CATEGORY


def _read_dish(product: dict) -> Dish:
    price = product["price"]
    has_one_price = price["low"] == price["high"]
    images = (product.get("images") or {}).get("data") or []
    image = images[0] if images else {}
    return Dish(
        name=clean_text(product["name"]),
        price_text=price["low_formatted"] if has_one_price else f"from {price['low_formatted']}",
        lowest_price=price["low"],
        description=clean_text(product.get("short_description")),
        image_url=image.get("absolute_urls", {}).get(IMAGE_WIDTH) or image.get("absolute_url", ""),
        is_sold_out=bool((product.get("badges") or {}).get("out_of_stock")),
    )
