"""Checks every reader with a small invented page that is built like the real one."""

import pytest

from menu_map.menu_types import MenuReadError, find_prices, is_special_name
from menu_map.readers import READERS
from menu_map.restaurants import RESTAURANTS, RESTAURANTS_BY_ID


def read(restaurant_id: str) -> list:
    restaurant = RESTAURANTS_BY_ID[restaurant_id]
    return READERS[restaurant.reader](restaurant)


def test_every_restaurant_has_a_reader_and_an_id_of_its_own():
    assert all(restaurant.reader in READERS for restaurant in RESTAURANTS)
    assert len(RESTAURANTS_BY_ID) == len(RESTAURANTS)


@pytest.mark.parametrize("restaurant_id", RESTAURANTS_BY_ID)
def test_a_redesigned_website_raises_an_error_and_never_an_empty_menu(restaurant_id, fake_internet):
    fake_internet["https://"] = "<html><body><h1>Our new website</h1></body></html>"
    restaurant = RESTAURANTS_BY_ID[restaurant_id]
    if restaurant.reader in ("menusifu", "square_online"):
        fake_internet["https://"] = {"message": "moved"}
    with pytest.raises(MenuReadError):
        read(restaurant_id)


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
    lunch, pizze = read("piatto-downtown")
    assert lunch.dishes[0].price_text == "$19"
    assert lunch.serving_times.describe() == "11:30 AM to 3:00 PM"
    assert pizze.dishes[0].price_text == "$20 (for Two) / $28"


def test_piatto_still_works_when_the_specials_page_fails(fake_internet):
    fake_internet["featured-locations"] = PIATTO_MENU
    assert [section.name for section in read("piatto-downtown")] == ["PIZZE"]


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


def test_prices_are_found_with_and_without_a_dollar_sign():
    assert find_prices("$19 or 9.54, not 10 pieces") == [19.0, 9.54]


def test_special_roll_is_sushi_and_not_an_offer():
    assert is_special_name("Everyday Specials")
    assert not is_special_name("Special Roll")
