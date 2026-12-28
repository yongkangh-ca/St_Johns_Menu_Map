"""Downloads places from Overture Maps (https://overturemaps.org), a free collection of place data.

OpenStreetMap misses many restaurants and websites. Overture has more of both, but also many places
that closed long ago. "confidence" (0 to 1) says how sure Overture is that a place still exists.
update_places.py uses this file.
"""

import re

import duckdb
import requests

BUCKET_URL = "https://overturemaps-us-west-2.s3.amazonaws.com/"
TIMEOUT_SECONDS = 60
# Overture's word for the place -> the words of OpenStreetMap: kind, and food if it says one
KIND_AND_FOOD = {
    "restaurant": ("restaurant", ""), "bistro": ("restaurant", ""), "diner": ("restaurant", ""),
    "cafeteria": ("restaurant", ""), "buffet_restaurant": ("restaurant", ""), "theme_restaurant": ("restaurant", ""),
    "canadian_restaurant": ("restaurant", "canadian"), "american_restaurant": ("restaurant", "american"),
    "asian_restaurant": ("restaurant", "asian"), "asian_fusion_restaurant": ("restaurant", "asian"),
    "african_restaurant": ("restaurant", "african"), "bangladeshi_restaurant": ("restaurant", "bangladeshi"),
    "barbecue_restaurant": ("restaurant", "barbecue"), "breakfast_and_brunch_restaurant": ("restaurant", "breakfast"),
    "burger_restaurant": ("restaurant", "burger"), "chicken_restaurant": ("restaurant", "chicken"),
    "chicken_wings_restaurant": ("restaurant", "wings"), "chinese_restaurant": ("restaurant", "chinese"),
    "egyptian_restaurant": ("restaurant", "egyptian"), "ethiopian_restaurant": ("restaurant", "ethiopian"),
    "european_restaurant": ("restaurant", "european"), "filipino_restaurant": ("restaurant", "filipino"),
    "fish_and_chips_restaurant": ("restaurant", "fish_and_chips"), "french_restaurant": ("restaurant", "french"),
    "greek_restaurant": ("restaurant", "greek"), "health_food_restaurant": ("restaurant", "healthy_food"),
    "indian_restaurant": ("restaurant", "indian"), "italian_restaurant": ("restaurant", "italian"),
    "japanese_restaurant": ("restaurant", "japanese"), "korean_restaurant": ("restaurant", "korean"),
    "mexican_restaurant": ("restaurant", "mexican"), "texmex_restaurant": ("restaurant", "tex-mex"),
    "middle_eastern_restaurant": ("restaurant", "middle_eastern"), "pakistani_restaurant": ("restaurant", "pakistani"),
    "persian_restaurant": ("restaurant", "persian"), "pizza_restaurant": ("restaurant", "pizza"),
    "pizza_delivery_service": ("restaurant", "pizza"), "ramen_restaurant": ("restaurant", "ramen"),
    "seafood_restaurant": ("restaurant", "seafood"), "steakhouse": ("restaurant", "steak_house"),
    "sushi_restaurant": ("restaurant", "sushi"), "syrian_restaurant": ("restaurant", "syrian"),
    "thai_restaurant": ("restaurant", "thai"), "vietnamese_restaurant": ("restaurant", "vietnamese"),
    "tapas_bar": ("restaurant", "tapas"), "pancake_house": ("restaurant", "pancake"),
    "bar_and_grill_restaurant": ("restaurant", "bar_and_grill"), "delicatessen": ("deli", ""),
    "fast_food_restaurant": ("fast_food", ""), "sandwich_shop": ("fast_food", "sandwich"),
    "food_truck_stand": ("fast_food", ""), "smoothie_juice_bar": ("fast_food", "juice"),
    "coffee_shop": ("cafe", "coffee_shop"), "cafe": ("cafe", ""), "tea_room": ("cafe", "tea"),
    "bakery": ("bakery", ""), "dessert_shop": ("bakery", "dessert"), "donut_shop": ("bakery", "donut"),
    "ice_cream_shop": ("ice_cream", ""), "candy_store": ("confectionery", "candy"),
    "chocolatier": ("confectionery", "chocolate"), "bar": ("bar", ""), "lounge": ("bar", ""),
    "sports_bar": ("bar", ""), "cocktail_bar": ("bar", "cocktails"), "beer_bar": ("bar", "beer"),
    "whiskey_bar": ("bar", "whisky"), "dive_bar": ("bar", ""), "gay_bar": ("bar", ""), "tiki_bar": ("bar", ""),
    "speakeasy": ("bar", "cocktails"), "dance_club": ("bar", ""), "pub": ("pub", ""), "irish_pub": ("pub", ""),
    "gastropub": ("pub", ""), "beer_garden": ("biergarten", ""), "brewery": ("brewery", ""),
}


def download_overture_places(area: str) -> list[dict]:
    """Return places written like OpenStreetMap's, with "confidence" added."""
    south, west, north, east = (float(number) for number in area.split(","))
    connection = duckdb.connect()
    connection.execute("INSTALL httpfs; LOAD httpfs; SET s3_region = 'us-west-2'")
    rows = connection.execute(
        f"""
        SELECT names.primary, taxonomy.primary, confidence, websites[1], socials[1], phones[1],
               addresses[1].freeform, addresses[1].locality, bbox.ymin, bbox.xmin
        FROM read_parquet('s3://overturemaps-us-west-2/release/{find_newest_release()}/theme=places/type=place/*')
        WHERE bbox.xmin BETWEEN {west} AND {east} AND bbox.ymin BETWEEN {south} AND {north}
          AND coalesce(operating_status, 'open') = 'open'
        ORDER BY confidence DESC, id
        """
    ).fetchall()
    return [write_like_openstreetmap(*row) for row in rows if row[1] in KIND_AND_FOOD]


def find_newest_release() -> str:
    page = requests.get(BUCKET_URL, params={"prefix": "release/", "delimiter": "/"}, timeout=TIMEOUT_SECONDS)
    page.raise_for_status()
    return max(re.findall(r"<Prefix>release/(\d[^/<]+)/", page.text))


def write_like_openstreetmap(name: str, kind_word: str, confidence: float, website: str | None, social: str | None,
                             phone: str | None, street_address: str | None, town: str | None,
                             latitude: float, longitude: float) -> dict:
    kind, food = KIND_AND_FOOD[kind_word]
    tags = {
        "name": name.strip(),
        "amenity": kind,
        "cuisine": food,
        "website": website or "",
        "contact:facebook": social or "",
        "phone": write_phone(phone or ""),
        "addr:street": write_full_street_words(street_address or ""),
        "addr:city": (town or "").replace("Mt ", "Mount "),
    }
    return {"lat": latitude, "lon": longitude, "confidence": confidence, "tags": tags}


def write_phone(phone: str) -> str:
    """+17095551234 becomes +1-709-555-1234, like OpenStreetMap writes it."""
    digits = re.sub(r"\D", "", phone)
    return re.sub(r"^1?(\d{3})(\d{3})(\d{4})$", r"+1-\1-\2-\3", digits)


def write_full_street_words(street_address: str) -> str:
    full_words = {
        "St": "Street", "Rd": "Road", "Dr": "Drive", "Ave": "Avenue", "Av": "Avenue", "Cres": "Crescent",
        "Pl": "Place", "Ln": "Lane", "Blvd": "Boulevard", "Pkwy": "Parkway", "Hgts": "Heights",
    }
    # Not at the start or after the house number: "12 St. Clare Avenue" is a saint, not a street
    return re.sub(r"(?<=[A-Za-z'.] )(St|Rd|Dr|Ave|Av|Cres|Pl|Ln|Blvd|Pkwy|Hgts)\b\.?(?= |,|$)",
                  lambda found: full_words[found[1]], street_address)
