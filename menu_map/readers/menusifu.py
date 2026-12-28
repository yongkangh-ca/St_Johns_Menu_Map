"""Reads menus from Menusifu, the ordering system of Sushi Island and Green Mango.

Its web shop loads the menu as JSON. That menu also says at what times each part is served.
"""

from menu_map.menu_types import (
    HIGHEST_DISH_PRICE,
    Dish,
    MenuReadError,
    MenuSection,
    clean_text,
    format_price,
    is_special_name,
)
from menu_map.restaurants import Restaurant
from menu_map.serving_times import ServingTimes
from menu_map.web_downloader import download_json

MENU_URL = (
    "https://order.mealkeyway.com/merchant/{merchant_id}/menu"
    "?productLine=ONLINE_ORDER&posPlatform=POS"
)
SECONDS_PER_MINUTE = 60


def read_menusifu(restaurant: Restaurant) -> list[MenuSection]:
    answer = download_json(MENU_URL.format(merchant_id=restaurant.reader_settings["merchant_id"]))
    if "menuCategories" not in answer:
        raise MenuReadError("The restaurant's online menu is not available right now.")

    times_by_group = {group["id"]: _read_group_times(group) for group in answer.get("groups", [])}
    sections = []
    for category in answer["menuCategories"]:
        times = times_by_group.get(category.get("groupId"))
        # Groups without any hours hold sauces and choices for other dishes, not dishes
        if category.get("hiddenCategory") or times is None:
            continue
        name = clean_text(category["name"].get("en"))
        dishes = [_read_dish(item) for item in category["saleItems"] if _is_dish(item)]
        if dishes:
            sections.append(
                MenuSection(
                    name=name,
                    dishes=dishes,
                    is_special=is_special_name(name),
                    serving_times=None if times.is_always else times,
                )
            )
    return sections


def _read_group_times(group: dict) -> ServingTimes | None:
    """All days had the same hours in every menu seen, so one start and end is enough."""
    hours_by_day = {int(day): hours for day, hours in group.get("groupHours", {}).items() if hours}
    if not hours_by_day:
        return None
    # Menusifu counts days from 1. We read 1 as Monday; Python counts Monday as 0.
    days = tuple(sorted(day - 1 for day in hours_by_day))
    first_hours = next(iter(hours_by_day.values()))[0]
    return ServingTimes(
        days=days,
        start_minute=first_hours["fromMidNightDis"] // SECONDS_PER_MINUTE,
        end_minute=first_hours["toMidNightDis"] // SECONDS_PER_MINUTE,
    )


def _item_price(item: dict) -> float:
    # Combos have "basePrice" instead of "price". Dishes sold in sizes have neither.
    return item.get("price") or item.get("basePrice") or 0


def _is_dish(item: dict) -> bool:
    """Leave out hidden things, and choices like "Not Spicy" that have the price 0."""
    is_hidden = item.get("hiddenItem") or item.get("disabled")
    has_no_price_set = _item_price(item) == 0 and ("price" in item or "basePrice" in item)
    return not is_hidden and not has_no_price_set and _item_price(item) <= HIGHEST_DISH_PRICE


def _read_dish(item: dict) -> Dish:
    price = _item_price(item)
    pictures = item.get("pics") or [""]
    return Dish(
        name=clean_text(item["name"].get("en")),
        price_text=format_price(price) if price else "",
        lowest_price=price or None,
        description=clean_text(item.get("description")),
        image_url=pictures[0],
        is_sold_out=bool(item.get("soldOut") or item.get("outOfStock")),
    )
