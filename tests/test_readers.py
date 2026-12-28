"""Checks every reader with a small invented page that is built like the real one."""

import pytest

from menu_map.menu_sources import MENU_SOURCES, MENU_SOURCES_BY_ID, MenuSource
from menu_map.menu_types import (
    MenuReadError,
    find_prices,
    is_special_name,
    write_quarter_dollars,
)
from menu_map.readers import READERS


def read(source_id: str) -> list:
    source = MENU_SOURCES_BY_ID[source_id]
    return READERS[source.reader](source)


def test_every_menu_has_a_reader_and_an_id_of_its_own():
    assert all(source.reader in READERS for source in MENU_SOURCES)
    assert len(MENU_SOURCES_BY_ID) == len(MENU_SOURCES)


@pytest.mark.parametrize("source_id", MENU_SOURCES_BY_ID)
def test_a_redesigned_website_raises_an_error_and_never_an_empty_menu(source_id, fake_internet):
    fake_internet["https://"] = "<html><body><h1>Our new website</h1></body></html>"
    if MENU_SOURCES_BY_ID[source_id].reader in ("menusifu", "square_online"):
        fake_internet["https://"] = {"message": "moved"}
    with pytest.raises(MenuReadError):
        read(source_id)


def test_menusifu_reads_prices_photos_and_lunch_hours(fake_internet):
    every_day = [str(day) for day in range(1, 8)]
    all_day_hours = [{"fromMidNightDis": 0, "toMidNightDis": 86399}]
    lunch_hours = [{"fromMidNightDis": 37800, "toMidNightDis": 54000}]
    fake_internet["mealkeyway"] = {
        "groups": [
            {"id": 1, "groupHours": dict.fromkeys(every_day, all_day_hours)},
            {"id": 2, "groupHours": dict.fromkeys(every_day, lunch_hours)},
            {"id": 3, "groupHours": dict.fromkeys(every_day, [])},
        ],
        "menuCategories": [
            {
                "name": {"en": "Rolls"},
                "groupId": 1,
                "saleItems": [
                    {"name": {"en": "Test Roll"}, "price": 6.5, "pics": ["https://pictures/roll.jpg"]},
                    {"name": {"en": "Combo"}, "basePrice": 37.99, "soldOut": True},
                    {"name": {"en": "Soup in two sizes"}},
                    {"name": {"en": "Not Spicy"}, "price": 0},
                    {"name": {"en": "Hidden"}, "price": 5, "hiddenItem": True},
                ],
            },
            {"name": {"en": "Lunch Special"}, "groupId": 2,
             "saleItems": [{"name": {"en": "Lunch 1"}, "price": 16.95}]},
            {"name": {"en": "Sauce choices"}, "groupId": 3,
             "saleItems": [{"name": {"en": "Mayo"}, "price": 1}]},
        ],
    }
    rolls, lunch = read("green-mango")
    assert [dish.name for dish in rolls.dishes] == ["Test Roll", "Combo", "Soup in two sizes"]
    assert rolls.dishes[0].price_text == "$6.50"
    assert rolls.dishes[0].image_url == "https://pictures/roll.jpg"
    assert rolls.dishes[1].is_sold_out
    assert rolls.dishes[2].lowest_price is None
    assert rolls.serving_times is None
    assert lunch.is_special
    assert lunch.serving_times.describe() == "10:30 AM to 3:00 PM"


def make_square_product(name: str, category: str | None, low: float, high: float) -> dict:
    return {
        "name": name,
        "short_description": "<p>Very&nbsp;good</p>",
        "price": {"low": low, "high": high, "low_formatted": f"${low:.2f}"},
        "category": {"data": {"name": category}} if category else None,
        "images": {"data": [{"absolute_url": "big", "absolute_urls": {"320": "small"}}]},
        "badges": {"out_of_stock": False},
    }


def test_square_reads_all_pages_and_leaves_out_test_products(fake_internet):
    pages = {"meta": {"pagination": {"total_pages": 2}}}
    fake_internet["page=1&"] = pages | {"data": [
        make_square_product("Thing without category", None, 9, 9),
        make_square_product("Curry", "Mains", 21.99, 24.99),
    ]}
    fake_internet["page=2&"] = pages | {"data": [
        make_square_product("Naan", "Bread", 3.49, 3.49),
        make_square_product("Custom order", "Bread", 3762.83, 3762.83),
    ]}
    sections = read("haveli")
    assert [section.name for section in sections] == ["Mains", "Bread", "Other"]
    curry = sections[0].dishes[0]
    assert (curry.price_text, curry.description, curry.image_url) == ("from $21.99", "Very good", "small")
    assert [dish.name for dish in sections[1].dishes] == ["Naan"]


def test_sprout_reads_sizes_and_descriptions(fake_internet):
    fake_internet["thesproutrestaurant"] = """
        <h2>Salads</h2>
        <h4>Beet Salad <em><img></em></h4><p>sm 9.54 | Lrg 16.9</p><p>Greens and beet</p>
        <h4>Big Salad</h4><p>18.9<br>Hummus, avocado</p>
        <h2>Contact</h2><p>Phone</p>"""
    (salads,) = read("the-sprout")
    beet, big = salads.dishes
    assert (beet.name, beet.price_text, beet.lowest_price) == ("Beet Salad", "small $9.54, large $16.90", 9.54)
    assert beet.description == "Greens and beet"
    assert (big.price_text, big.description) == ("$18.90", "Hummus, avocado")


def test_ches_reads_prices_beside_and_below_the_dish(fake_internet):
    def make_line(html: str) -> str:
        return f"<div data-sqsp-text-block-content>{html}</div>"

    fake_internet["chessfishandchips"] = (
        '<img data-src="https://pictures/Square.png"><img data-src="https://pictures/fish.png">'
        + make_line("<h1>Appetizers</h1>")
        + make_line("<h4>ONION RINGS</h4>")
        + make_line("<p>Small Rings - <strong>$5.99</strong></p>")
        + make_line("<h1>Everyday Specials</h1>")
        + make_line("<h4>FAMILY BOX</h4><p>Two burgers</p><p>cheese is extra</p>")
        + make_line("<h2>$18.99</h2>")
    )
    appetizers, specials = read("ches")
    assert (appetizers.dishes[0].name, appetizers.dishes[0].description) == ("Small Rings", "Onion rings")
    assert appetizers.photo_urls == ["https://pictures/fish.png?format=500w"]
    assert specials.is_special
    assert specials.dishes[0].name == "FAMILY BOX"
    assert specials.dishes[0].description == "Two burgers cheese is extra"


def test_bigs_reads_section_names_from_the_links(fake_internet):
    fake_internet["thebigsgrill"] = """
        <a href="#burgers">big Burgers</a>
        <div id="slides-burgers"><img src="https://pictures/burger.jpg"></div>
        <ul class="dishcat" id="burgers"><li><div class="dish"><strong class="title">Test Burger</strong>
        <span class="price">$23.99</span><p class="desc"><!-- wp --><p>Bacon</p></p></div></li></ul>"""
    (burgers,) = read("bigs")
    assert burgers.name == "Big Burgers"
    assert burgers.dishes[0].price_text == "$23.99"
    assert burgers.photo_urls == ["https://pictures/burger.jpg"]


PIATTO_MENU = """
    <div class="menu-section"><div class="menu-section-title">PIZZE</div><div class="menu-item">
    <span class="menu-item-price-top"><span>$</span>20 (for Two) / <span>$</span>28</span>
    <div class="menu-item-title">Test Pizza</div><div class="menu-item-description">Basil</div></div></div>"""


def test_piatto_puts_the_lunch_special_first(fake_internet):
    fake_internet["daily-specials"] = (
        "<h2>$19 LUNCH SPECIAL</h2><p>Any small pizza, available&nbsp; from 11:30 am to 3:00 pm</p>"
    )
    fake_internet["featured-locations"] = PIATTO_MENU
    lunch, pizze = read("piatto")
    assert lunch.dishes[0].price_text == "$19"
    assert lunch.serving_times.describe() == "11:30 AM to 3:00 PM"
    assert pizze.dishes[0].price_text == "$20 (for Two) / $28"


def test_piatto_still_works_when_the_specials_page_fails(fake_internet):
    fake_internet["featured-locations"] = PIATTO_MENU
    assert [section.name for section in read("piatto")] == ["PIZZE"]


def test_pizza_house_reads_the_days_of_an_offer(fake_internet):
    fake_internet["pizzahousenl"] = """
        <div class="erm_menu"><h1 class="erm_title">EARLY WEEK (MONDAY TO WEDNESDAY)</h1><ul>
        <li class="erm_product"><img class="erm_product_image" src="https://pictures/pizza.jpg">
        <h3 class="erm_product_title">LARGE PIZZA</h3>
        <div class="erm_product_price"><span class="price">12.99</span></div></li></ul></div>"""
    (early_week,) = read("pizza-house")
    assert early_week.serving_times.describe() == "Mon to Wed"
    assert early_week.dishes[0].price_text == "$12.99"
    assert early_week.dishes[0].image_url == "https://pictures/pizza.jpg"


def test_menu_pictures_are_found_in_full_size_and_only_once(fake_internet):
    fake_internet["hungryheart"] = """
        <img alt="logo" src="https://pictures/logo.png">
        <img alt="New Menu Screen.jpg" src="https://pictures/menu.jpg/v1/fill/w_9,blur_2/menu.jpg">
        <img alt="New Menu Screen.jpg" src="https://pictures/menu.jpg/v1/fill/w_99/menu.jpg">"""
    (printed_menu,) = read("hungry-heart")
    assert printed_menu.menu_picture_urls == ["https://pictures/menu.jpg"]


def test_dish_cards_reads_headings_photos_and_dishes(fake_internet):
    fake_internet["cards.example"] = """
        <h2>Starters</h2><img class="wide" data-src="/wide.jpg">
        <div class="card"><b>Soup</b><i>$18 3/4</i><p>Hot</p><u style="background-image:url('/soup.jpg')"></u></div>
        <div class="card"><b>Soup</b><i>$18 3/4</i></div>
        <h2>Empty</h2>
        <h2>Daily specials</h2><div class="card"><b>Pie</b></div>"""
    source = MenuSource(
        "cards", "https://cards.example/menu", "dish_cards", (),
        reader_settings={"section_title": "h2", "section_photo": ".wide", "card": ".card",
                         "name": "b", "price": "i", "description": "p", "image": "u"},
    )
    starters, specials = READERS["dish_cards"](source)
    (soup,) = starters.dishes
    assert (soup.price_text, soup.lowest_price, soup.description) == ("$18.75", 18.75, "Hot")
    assert soup.image_url == "https://cards.example/soup.jpg"
    assert starters.photo_urls == ["https://cards.example/wide.jpg"]
    assert specials.is_special
    assert (specials.dishes[0].name, specials.dishes[0].lowest_price) == ("Pie", None)


def test_dish_cards_can_take_the_section_from_inside_the_card(fake_internet):
    fake_internet["marybrowns"] = """
        <div class="item meal-content"><div class="header-cat"><h2>Chicken</h2></div><h3>Test Box</h3></div>
        <div class="item meal-content"><div class="header-cat"><h2>Sides</h2></div><h3>Test Fries</h3></div>"""
    assert [(section.name, section.dishes[0].name) for section in read("mary-browns")] == [
        ("Chicken", "Test Box"), ("Sides", "Test Fries"),
    ]


def test_menu_files_are_listed_once_and_without_catering(fake_internet):
    fake_internet["dukeofduckworth"] = """
        <a href="/files/Food_Menu_25.pdf">Download</a><a href="/files/drinks.pdf">Drinks</a>
        <a href="/files/drinks.pdf">Drinks</a><a href="/files/catering.pdf">Catering</a>"""
    (files,) = read("duke-of-duckworth")
    assert [(menu_file.title, menu_file.url) for menu_file in files.documents] == [
        ("Food Menu 25", "https://www.dukeofduckworth.com/files/Food_Menu_25.pdf"),
        ("Drinks", "https://www.dukeofduckworth.com/files/drinks.pdf"),
    ]


def test_rj_pinoy_finds_the_photo_with_the_name_of_the_dish(fake_internet):
    fake_internet["rjpinoyyum"] = """
        <img data-src="https://pictures/Onion+Rings.jpg">
        <div class="sqs-html-content"><p>onion rings - $8.39</p><p>With dip</p></div>"""
    dish = read("rj-pinoy-yum")[0].dishes[0]
    assert (dish.name, dish.price_text, dish.description) == ("Onion rings", "$8.39", "With dip")
    assert dish.image_url.startswith("https://pictures/Onion+Rings.jpg")


def test_quarter_dollars_become_cents():
    assert write_quarter_dollars("$18 3/4") == "$18.75"
    assert write_quarter_dollars("$20") == "$20"


def test_prices_are_found_with_and_without_a_dollar_sign():
    assert find_prices("$19 or 9.54, not 10 pieces") == [19.0, 9.54]


def test_special_roll_is_sushi_and_not_an_offer():
    assert is_special_name("Everyday Specials")
    assert not is_special_name("Special Roll")
