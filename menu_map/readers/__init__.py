"""One reader for each kind of menu page.

Every reader is a function that takes a MenuSource and returns a list of MenuSection,
or raises MenuReadError. `READERS` maps the reader name in menu_sources.py to its function.
"""

from menu_map.readers.dish_cards import read_dish_cards
from menu_map.readers.menu_documents import read_menu_documents
from menu_map.readers.menusifu import read_menusifu
from menu_map.readers.restaurant_pages import (
    read_bigs,
    read_ches,
    read_piatto,
    read_pizza_house,
    read_rj_pinoy,
    read_sprout,
)
from menu_map.readers.menu_pictures import read_menu_pictures
from menu_map.readers.square_online import read_square_online

READERS = {
    "bigs": read_bigs,
    "ches": read_ches,
    "dish_cards": read_dish_cards,
    "menu_documents": read_menu_documents,
    "menu_pictures": read_menu_pictures,
    "menusifu": read_menusifu,
    "piatto": read_piatto,
    "pizza_house": read_pizza_house,
    "rj_pinoy": read_rj_pinoy,
    "sprout": read_sprout,
    "square_online": read_square_online,
}
