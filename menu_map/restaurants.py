"""The restaurants on the map. To add one, add it to RESTAURANTS (see README.md).

The places were chosen by hand: well known in St. John's, not expensive, and with a menu that a
program may read. Positions come from OpenStreetMap.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Restaurant:
    id: str  # used in web addresses: small letters and "-" only
    name: str
    kind_of_food: str
    address: str
    latitude: float
    longitude: float
    website: str  # for the visitor
    menu_url: str  # what the reader opens, and the "source" link on the page
    reader: str  # a name from menu_map/readers/__init__.py
    reader_settings: dict = field(default_factory=dict)
    note: str = ""


RESTAURANTS = [
    Restaurant(
        id="rocket-bakery",
        name="Rocket Bakery & Fresh Food",
        kind_of_food="Bakery, cafe",
        address="294 Water Street",
        latitude=47.56208,
        longitude=-52.70980,
        website="https://rocketfood.ca/",
        menu_url="https://preorder-rocketbakery.square.site/",
        reader="square_online",
        reader_settings={
            "user_id": "153834631",
            "site_id": "645932596410769532",
            # Things to take home, not things to eat there
            "hidden_categories": [
                "Coffee Beans",
                "Coffee Accessories",
                "Grocery",
                "Packaged-Bakery",
                "Packaged Goodies!",
                "Other",
            ],
        },
        note="Prices are from the pre-order shop.",
    ),
    Restaurant(
        id="hungry-heart",
        name="Hungry Heart Cafe",
        kind_of_food="Cafe, brunch",
        address="77 Charter Avenue",
        latitude=47.58645,
        longitude=-52.69138,
        website="https://www.hungryheartcafe.ca/",
        menu_url="https://www.hungryheartcafe.ca/food",
        reader="menu_pictures",
        reader_settings={"picture_pattern": r"menu screen"},
        note="A social enterprise of Stella's Circle.",
    ),
    Restaurant(
        id="the-sprout",
        name="The Sprout",
        kind_of_food="Vegetarian, vegan",
        address="364 Duckworth Street",
        latitude=47.56273,
        longitude=-52.70973,
        website="https://thesproutrestaurant.com/",
        menu_url="https://thesproutrestaurant.com/",
        reader="sprout",
    ),
    Restaurant(
        id="yellowbelly",
        name="YellowBelly Brewery",
        kind_of_food="Pub food, brewery",
        address="288 Water Street",
        latitude=47.56216,
        longitude=-52.70970,
        website="https://www.yellowbellybrewery.com/",
        menu_url="https://www.yellowbellybrewery.com/food/",
        reader="menu_pictures",
        reader_settings={"picture_pattern": r"DT-Menu"},
    ),
    Restaurant(
        id="piatto-downtown",
        name="Piatto Pizzeria",
        kind_of_food="Pizza, Italian",
        address="377 Duckworth Street",
        latitude=47.56237,
        longitude=-52.71021,
        website="https://www.piattopizzeria.com/",
        menu_url="https://www.piattopizzeria.com/featured-locations/st-johns-downtown",
        reader="piatto",
        reader_settings={"specials_url": "https://www.piattopizzeria.com/daily-specials"},
        note="A new pizza of the week starts every Wednesday (on their Instagram).",
    ),
    Restaurant(
        id="ches",
        name="Ches's Famous Fish & Chips",
        kind_of_food="Fish and chips",
        address="9 Freshwater Road",
        latitude=47.56390,
        longitude=-52.71572,
        website="https://www.chessfishandchips.ca/",
        menu_url="https://www.chessfishandchips.ca/menu-1",
        reader="ches",
    ),
    Restaurant(
        id="bigs",
        name="The Bigs Ultimate Sports Grill",
        kind_of_food="Burgers, wings",
        address="290 Freshwater Road",
        latitude=47.56318,
        longitude=-52.74189,
        website="https://thebigsgrill.ca/",
        menu_url="https://thebigsgrill.ca/menu/",
        reader="bigs",
    ),
    Restaurant(
        id="green-mango",
        name="Green Mango",
        kind_of_food="Thai",
        address="1 Kiwanis Street",
        latitude=47.55080,
        longitude=-52.78016,
        website="https://www.greenmangonl.com/",
        menu_url="https://order.mealkeyway.com/merchant/486e61506f4478584c62777477367a756e66715a43773d3d/main",
        reader="menusifu",
        reader_settings={"merchant_id": "486e61506f4478584c62777477367a756e66715a43773d3d"},
    ),
    Restaurant(
        id="sushi-island-water-street",
        name="Sushi Island, Water Street",
        kind_of_food="Sushi, Japanese",
        address="210 Water Street",
        latitude=47.56382,
        longitude=-52.70748,
        website="https://www.sushiisland.ca/",
        menu_url="https://order.mealkeyway.com/merchant/345435636c70564b436c795a4634694f4d476d4958513d3d/main",
        reader="menusifu",
        reader_settings={"merchant_id": "345435636c70564b436c795a4634694f4d476d4958513d3d"},
    ),
    Restaurant(
        id="sushi-island-kenmount",
        name="Sushi Island, Kenmount Road",
        kind_of_food="Sushi, Japanese",
        address="394 Kenmount Road",
        latitude=47.54899,
        longitude=-52.78420,
        website="https://www.sushiisland.ca/",
        menu_url="https://order.mealkeyway.com/merchant/55386c31494f6170334a4c3741675165712f58475a773d3d/main",
        reader="menusifu",
        reader_settings={"merchant_id": "55386c31494f6170334a4c3741675165712f58475a773d3d"},
    ),
    Restaurant(
        id="haveli",
        name="Haveli Restaurant",
        kind_of_food="Indian, Pakistani",
        address="11 Waldegrave Street",
        latitude=47.55903,
        longitude=-52.71285,
        website="https://www.havelirestaurantnl.ca/",
        menu_url="https://www.havelirestaurantnl.ca/",
        reader="square_online",
        reader_settings={"user_id": "149770926", "site_id": "177739179513995552"},
    ),
    Restaurant(
        id="pizza-house",
        name="Pizza House",
        kind_of_food="Pizza",
        address="430 Torbay Road",
        latitude=47.60629,
        longitude=-52.71918,
        website="https://pizzahousenl.ca/",
        menu_url="https://pizzahousenl.ca/special/",
        reader="pizza_house",
        note="Only the specials are shown here. The full menu is on their website.",
    ),
]

RESTAURANTS_BY_ID = {restaurant.id: restaurant for restaurant in RESTAURANTS}
