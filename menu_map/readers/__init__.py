"""One reader for each kind of menu page.

Every reader is a function that takes a Restaurant and returns a list of MenuSection,
or raises MenuReadError. `READERS` maps the reader name in restaurants.py to its function.
"""

from menu_map.readers.menusifu import read_menusifu
from menu_map.readers.restaurant_pages import (
    read_bigs,
    read_ches,
    read_piatto,
    read_pizza_house,
    read_sprout,
)
from menu_map.readers.menu_pictures import read_menu_pictures
from menu_map.readers.square_online import read_square_online

READERS = {
    "bigs": read_bigs,
    "ches": read_ches,
    "menu_pictures": read_menu_pictures,
    "menusifu": read_menusifu,
    "piatto": read_piatto,
    "pizza_house": read_pizza_house,
    "sprout": read_sprout,
    "square_online": read_square_online,
}
