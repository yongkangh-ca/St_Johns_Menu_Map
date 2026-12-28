"""All menus we can read, and which places on the map each menu belongs to.

A place on the map comes from places.json. A MenuSource is matched to places by name, so one
menu can serve all branches of a chain. To add a menu, add it to MENU_SOURCES (see README.md).
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MenuSource:
    id: str  # used in web addresses: small letters and "-" only
    menu_url: str  # what the reader opens, and the "source" link on the page
    reader: str  # a name from menu_map/readers/__init__.py
    # Names in places.json. Capital letters, accents and signs do not matter.
    place_names: tuple[str, ...]
    # Only for branches with menus of their own: a part of the address
    address_part: str = ""
    reader_settings: dict = field(default_factory=dict)
    note: str = ""


def _menusifu(source_id: str, merchant_id: str, place_name: str, address_part: str = "") -> MenuSource:
    return MenuSource(
        id=source_id,
        menu_url=f"https://order.mealkeyway.com/merchant/{merchant_id}/main",
        reader="menusifu",
        place_names=(place_name,),
        address_part=address_part,
        reader_settings={"merchant_id": merchant_id},
    )


def _square(source_id: str, menu_url: str, user_id: str, site_id: str, place_names: tuple[str, ...],
            hidden_categories: tuple[str, ...] = (), note: str = "") -> MenuSource:
    return MenuSource(
        id=source_id,
        menu_url=menu_url,
        reader="square_online",
        place_names=place_names,
        reader_settings={
            "user_id": user_id,
            "site_id": site_id,
            "hidden_categories": hidden_categories,
        },
        note=note,
    )


def _documents(source_id: str, menu_url: str, *place_names: str, link_pattern: str = r"\.pdf") -> MenuSource:
    return MenuSource(
        id=source_id,
        menu_url=menu_url,
        reader="menu_documents",
        place_names=place_names,
        reader_settings={"link_pattern": link_pattern},
    )


def _pictures(source_id: str, menu_url: str, picture_pattern: str, *place_names: str) -> MenuSource:
    return MenuSource(
        id=source_id,
        menu_url=menu_url,
        reader="menu_pictures",
        place_names=place_names,
        reader_settings={"picture_pattern": picture_pattern},
    )


def _jungle_jims(source_id: str, page_name: str, address_part: str) -> MenuSource:
    menu_url = f"https://junglejims.ca/menu/{page_name}/main-menu/"
    return MenuSource(
        id=source_id,
        menu_url=menu_url,
        reader="dish_cards",
        place_names=("Jungle Jim's", "Jungle Jims"),
        address_part=address_part,
        reader_settings={
            "section_title": ".jjmm-menu-section__title",
            "card": ".jjmm-menu-item",
            "name": "h3",
            "price": ".jjmm-menu-item__price",
            "description": ".jjmm-menu-item__description",
            "image": ".jjmm-menu-item__image",
        },
    )


MENU_SOURCES = [
    # ---------- Ordering systems: dishes, prices and photos ----------
    _menusifu("sushi-island-water-street", "345435636c70564b436c795a4634694f4d476d4958513d3d", "Sushi Island", "Water Street"),
    _menusifu("sushi-island-kenmount", "55386c31494f6170334a4c3741675165712f58475a773d3d", "Sushi Island", "Kenmount Road"),
    _menusifu("sushi-island-white-rose", "65385a39514f614e724a4c70587951436e354a7442513d3d", "Sushi Island", "White Rose Drive"),
    _menusifu("ocean-sushi", "49666f766e43436b4d374b4e476169537575533047673d3d", "Ocean Sushi"),
    _menusifu("green-mango", "486e61506f4478584c62777477367a756e66715a43773d3d", "Green Mango"),
    _square("haveli", "https://www.havelirestaurantnl.ca/", "149770926", "177739179513995552", ("Haveli Restaurant",)),
    _square(
        "rocket-bakery", "https://preorder-rocketbakery.square.site/", "153834631", "645932596410769532",
        ("Rocket Bakery",),
        # Things to take home, not things to eat there
        ("Coffee Beans", "Coffee Accessories", "Grocery", "Packaged-Bakery", "Packaged Goodies!", "Other"),
        "Prices are from the pre-order shop.",
    ),
    _square(
        "bannerman", "https://www.bannermanbrewing.com/", "148686323", "373099779148004509",
        ("Bannerman Brewing Co.",), ("MERCH", "GIFT CARDS"),
        "This is the brewery's shop. Ask there for the food of the day.",
    ),
    _square(
        "banished", "https://www.banished.ca/", "139520224", "822972932358693175",
        ("Banished Brewing", "Banished Brewing Beer Garden"), ("Merch", "MERCH", "Gift Cards"),
        "This is the brewery's shop. Ask there for the food of the day.",
    ),
    # ---------- Menus written into the restaurant's own page ----------
    MenuSource(
        "the-sprout", "https://thesproutrestaurant.com/", "sprout", ("The Sprout Restaurant",)),
    MenuSource(
        "ches", "https://www.chessfishandchips.ca/menu-1", "ches",
        ("Ches' Fish & Chips", "Ches's Fish and Chips")),
    MenuSource(
        "bigs", "https://thebigsgrill.ca/menu/", "bigs", ("The Bigs Ultimate Sports Grill",)),
    MenuSource(
        "piatto", "https://www.piattopizzeria.com/featured-locations/st-johns-downtown", "piatto",
        ("Piatto", "Piatto Restaurant"),
        reader_settings={"specials_url": "https://www.piattopizzeria.com/daily-specials"},
        note="This is the downtown menu. A new pizza of the week starts every Wednesday (on their Instagram).",
    ),
    MenuSource(
        "pizza-house", "https://pizzahousenl.ca/special/", "pizza_house", ("Pizza House",),
        note="Only the specials are shown here. The full menu is on their website.",
    ),
    MenuSource(
        "rj-pinoy-yum", "https://www.rjpinoyyumonline.com/menu", "rj_pinoy", ("RJ Pinoy Yum",)),
    MenuSource(
        "vu", "https://www.vustjohns.ca/menus.html", "dish_cards", ("VU Resto & Bar",),
        reader_settings={"card": "li:has(.price):has(h3)", "name": "h3", "price": ".price", "description": ".cat"},
        note="Lunch, brunch, dinner and dessert are in one list.",
    ),
    _jungle_jims("jungle-jims-topsail", "st-johns-topsail-road", "Topsail Road"),
    _jungle_jims("jungle-jims-torbay", "st-johns-torbay-road", "Torbay Road"),
    MenuSource(
        "wing-n-it", "https://wingnit.ca/menu", "dish_cards", ("Wing'N It",),
        reader_settings={
            "section_title": ".menu_category",
            "section_photo": ".menu-img-wrapper img",
            "card": ".menu_item",
            "name": ".menu_title",
            "price": ".price",
            "description": "p",
        },
        note="Their website shows no prices.",
    ),
    MenuSource(
        "mary-browns", "https://marybrowns.com/menu/", "dish_cards", ("Mary Brown's", "Mary Browns"),
        reader_settings={
            "card": ".item.meal-content",
            "card_section": ".header-cat h2",
            "name": "h3",
            "description": ".summary p",
            "image": "resp-image",
        },
        note="Their website shows no prices.",
    ),
    MenuSource(
        "jack-astors", "https://jackastors.com/menu", "dish_cards", ("Jack Astor's",),
        reader_settings={
            "section_title": ".sir-menu__title",
            "card": ".sir-menuitem",
            "name": ".sir-menuitem__title",
            "price": ".sir-menuitem__price",
            "description": ".sir-menuitem__description",
        },
        note="This is the menu of the whole chain. Prices in St. John's can be different.",
    ),
    MenuSource(
        "thai-express", "https://thaiexpress.ca/en/menu/", "dish_cards", ("Thai Express",),
        reader_settings={
            "card": "article.elementor-post",
            "card_section": ".elementor-post__badge",
            "name": ".elementor-post__title",
            "description": ".elementor-post__excerpt",
            "image": ".elementor-post__thumbnail img",
        },
        note="This is the menu of the whole chain, without prices.",
    ),
    MenuSource(
        "beavertails", "https://beavertails.com/products", "dish_cards", ("Beavertails",),
        reader_settings={
            "card": ".product-tile",
            "card_section": ".tag",
            "name": "h5",
            "description": ".description",
            "image": "img",
        },
        note="This is the menu of the whole chain, without prices.",
    ),
    # ---------- Menus as pictures ----------
    _pictures("hungry-heart", "https://www.hungryheartcafe.ca/food", r"menu screen", "Hungry Heart"),
    _pictures("yellowbelly", "https://www.yellowbellybrewery.com/food/", r"DT-Menu", "Yellowbelly Brewery"),
    _pictures("wedgwood", "https://www.wedgwoodcafe.com/lunch-menu", r"Lunch-Menu", "Wedgwood Cafe & Catering"),
    _pictures(
        "newfoundland-chocolate", "https://www.newfoundlandchocolatecompany.com/pages/cafe-menu", r"_Menu.*\.jpg",
        "Newfoundland Chocolate Cafe", "Newfoundland Chocolate Company"),
    # ---------- Menus as PDF files ----------
    _documents("battery-cafe", "https://www.batterycafe.ca/our-menu", "Battery Cafe"),
    _documents("black-cat", "https://blackcatpizzeria.ca/", "Black Cat Pizzeria"),
    _documents("coffee-matters", "https://www.coffeematters.ca/", "Coffee Matters", "Coffee Matters Paradise"),
    _documents("cojones", "https://cojones.ca/our-menu", "Cojones", "Cojones Tacos & Tequila"),
    _documents("duke-of-duckworth", "https://www.dukeofduckworth.com/menu", "Duke of Duckworth"),
    _documents("keiths-diner", "https://keithsdiner.ca/menu", "Keith's Diner"),
    _documents("liv", "https://www.livrestaurant.ca/menu", "LIV"),
    _documents("merchant-tavern", "https://www.themerchanttavern.ca/", "Merchant Tavern"),
    _documents("the-rock", "https://therocksteakhouse.com/menus/", "The Rock"),
]

MENU_SOURCES_BY_ID = {source.id: source for source in MENU_SOURCES}
