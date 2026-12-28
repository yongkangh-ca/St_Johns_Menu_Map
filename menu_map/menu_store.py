"""Keeps each menu in memory for a while, so the restaurants' websites are not asked too often.

A menu is read when somebody looks at it. If a website stops answering, visitors get the last
menu we read, clearly marked as old.
"""

import logging
import statistics
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from menu_map.menu_types import Dish, MenuReadError, MenuSection, is_dish_of_the_day
from menu_map.readers import READERS
from menu_map.restaurants import Restaurant
from menu_map.serving_times import now_in_newfoundland

MENU_IS_FRESH_SECONDS = 30 * 60
# Even the "Read again" button cannot ask a restaurant's website more often than this
SHORTEST_WAIT_SECONDS = 60

# Drinks, sauces and party trays would pull the "typical price" away from a normal meal
MEAL_PRICE_RANGE = (8.0, 45.0)

log = logging.getLogger(__name__)


@dataclass
class SavedMenu:
    sections: list[MenuSection]
    read_at: datetime
    age_clock: float  # from time.monotonic(), which never jumps when the clock is changed


class MenuStore:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._saved_menus: dict[str, SavedMenu] = {}
        self._last_failures: dict[str, float] = {}
        self._locks: dict[str, threading.Lock] = {}
        self._locks_guard = threading.Lock()

    def get_menu(self, restaurant: Restaurant, wants_new: bool = False) -> dict:
        """Return the menu as plain data for the web page. Raises MenuReadError if there is none."""
        # One lock for each restaurant: ten visitors at once still cause only one download
        with self._lock_for(restaurant.id):
            saved = self._saved_menus.get(restaurant.id)
            longest_age = SHORTEST_WAIT_SECONDS if wants_new else MENU_IS_FRESH_SECONDS
            if saved and self._clock() - saved.age_clock < longest_age:
                return _describe_menu(restaurant, saved, is_old=False)
            try:
                saved = self._read_menu(restaurant)
            except MenuReadError as error:
                if saved is None:
                    raise
                log.warning("Showing an old menu for %s: %s", restaurant.id, error)
                return _describe_menu(restaurant, saved, is_old=True)
            return _describe_menu(restaurant, saved, is_old=False)

    def _read_menu(self, restaurant: Restaurant) -> SavedMenu:
        last_failure = self._last_failures.get(restaurant.id)
        if last_failure is not None and self._clock() - last_failure < SHORTEST_WAIT_SECONDS:
            raise MenuReadError("The restaurant's website did not answer. Try again in a minute.")
        try:
            sections = READERS[restaurant.reader](restaurant)
            if not sections:
                raise MenuReadError("The restaurant's online menu is empty right now.")
        except MenuReadError:
            self._last_failures[restaurant.id] = self._clock()
            raise
        except Exception as error:
            # A redesigned website can break a reader in any way. One broken reader must not
            # break the page, but the log needs the details.
            log.exception("The reader for %s failed", restaurant.id)
            self._last_failures[restaurant.id] = self._clock()
            raise MenuReadError("The restaurant's menu changed, and we cannot read it.") from error
        saved = SavedMenu(sections, now_in_newfoundland(), self._clock())
        self._saved_menus[restaurant.id] = saved
        return saved

    def _lock_for(self, restaurant_id: str) -> threading.Lock:
        with self._locks_guard:
            return self._locks.setdefault(restaurant_id, threading.Lock())


def _describe_menu(restaurant: Restaurant, saved: SavedMenu, is_old: bool) -> dict:
    # "Served now" is worked out for every visit: a saved menu gets older, lunch ends
    now = now_in_newfoundland()
    all_dishes = [dish for section in saved.sections for dish in section.dishes]
    sections = [_describe_section(section, now) for section in saved.sections]
    # What is special today comes first. sort() keeps the restaurant's own order for the rest.
    sections.sort(key=lambda section: not section["isToday"])
    return {
        "restaurantId": restaurant.id,
        "readAt": saved.read_at.isoformat(),
        "isOld": is_old,
        "typicalPrice": find_typical_price(all_dishes),
        "sections": sections,
    }


def _describe_section(section: MenuSection, now: datetime) -> dict:
    times = section.serving_times
    # Special offers, and menus with their own hours such as lunch, make up "today"
    is_right_day = times is None or times.is_on_day_of(now)
    is_today = (section.is_special or times is not None) and is_right_day
    return {
        "name": section.name,
        "isToday": is_today,
        "isSpecial": section.is_special,
        "servedWhen": times.describe() if times else "",
        "isServedNow": times.includes(now) if times else True,
        "menuPictureUrls": section.menu_picture_urls,
        "photoUrls": section.photo_urls,
        "dishes": [
            _describe_dish(dish, is_today=is_today or is_dish_of_the_day(dish))
            for dish in section.dishes
        ],
    }


def _describe_dish(dish: Dish, is_today: bool) -> dict:
    return {
        "name": dish.name,
        "priceText": dish.price_text,
        "lowestPrice": dish.lowest_price,
        "description": dish.description,
        "imageUrl": dish.image_url,
        "isSoldOut": dish.is_sold_out,
        "isToday": is_today and not dish.is_sold_out,
    }


def find_typical_price(dishes: list[Dish]) -> float | None:
    """The middle price of the dishes that cost as much as a meal."""
    lowest, highest = MEAL_PRICE_RANGE
    meal_prices = [
        dish.lowest_price
        for dish in dishes
        if dish.lowest_price and lowest <= dish.lowest_price <= highest
    ]
    return round(statistics.median(meal_prices), 2) if meal_prices else None
