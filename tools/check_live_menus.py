"""Reads every real menu now and prints what it found. Run it when a menu looks wrong.

    uv run python tools/check_live_menus.py           all restaurants
    uv run python tools/check_live_menus.py ches      one restaurant, with all its dishes

Ends with exit code 1 when a restaurant could not be read. This needs the internet, so it is
not part of the tests.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
# Dish names can have signs that the old Windows code page cannot print
sys.stdout.reconfigure(encoding="utf-8")

from menu_map.menu_store import find_typical_price  # noqa: E402
from menu_map.menu_types import MenuReadError  # noqa: E402
from menu_map.readers import READERS  # noqa: E402
from menu_map.restaurants import RESTAURANTS, RESTAURANTS_BY_ID, Restaurant  # noqa: E402


def read_or_get_error(restaurant: Restaurant) -> list | str:
    try:
        return READERS[restaurant.reader](restaurant)
    except MenuReadError as error:
        return str(error)


def print_dishes(sections: list) -> None:
    for section in sections:
        served_when = section.serving_times.describe() if section.serving_times else ""
        print(f"\n  [{section.name}] special={section.is_special} {served_when}")
        for picture_url in section.menu_picture_urls:
            print(f"    picture {picture_url}")
        for dish in section.dishes:
            print(f"    {dish.price_text:<30} {dish.name} | {dish.description[:70]}")


def main() -> int:
    wanted_ids = sys.argv[1:]
    restaurants = [RESTAURANTS_BY_ID[wanted_id] for wanted_id in wanted_ids] or RESTAURANTS
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(read_or_get_error, restaurants))

    failure_count = 0
    for restaurant, result in zip(restaurants, results):
        if isinstance(result, str):
            failure_count += 1
            print(f"FAIL {restaurant.id}: {result}")
            continue
        dishes = [dish for section in result for dish in section.dishes]
        photo_count = sum(bool(dish.image_url) for dish in dishes)
        photo_count += sum(len(section.photo_urls) for section in result)
        picture_count = sum(len(section.menu_picture_urls) for section in result)
        print(
            f"OK   {restaurant.id}: {len(result)} sections, {len(dishes)} dishes, "
            f"{photo_count} photos, {picture_count} menu pictures, "
            f"typical price {find_typical_price(dishes)}"
        )
        if wanted_ids:
            print_dishes(result)
    print(f"{len(restaurants) - failure_count} of {len(restaurants)} menus could be read.")
    return 1 if failure_count else 0


if __name__ == "__main__":
    sys.exit(main())
