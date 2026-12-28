"""Corrections by hand for the OpenStreetMap data. tools/update_places.py uses them.

Better still: correct the place on https://www.openstreetmap.org, then remove the line here.
"""

# Dead addresses, or addresses that now belong to somebody else. Checked in December 2026.
WRONG_WEBSITES = {
    "https://www.chafeslanding.com/",  # now a gambling site
    "https://flamingskillet.com",  # now a gambling site
    "https://noodlenami.ca/newfoundland/",  # now has gambling pages
    "http://www.chinchedbistro.com/",
    "http://www.graciejoes.com/",
    "http://www.manna.nf.ca/",
    "http://www.partyongeorge.ca",
    "http://www.quiznos.ca/Home.aspx",
    "https://bigbitepita.ca/",
    "https://caribbeancornernl.com/",
    "https://desimealrestaurant.com",
    "https://pizza-supreme.business.site",
    "https://stjohns.gahan.ca/",
    "https://www.indiagatenl.ca",
    "https://www.njskitchen.com/index.html",
}

# Name of the place -> its website
BETTER_WEBSITES = {
    "Celtic Hearth": "https://celtichearth.ca/",
    "Manna Bakery": "https://mannabakery.ca/",
    "No Name Pizza": "https://www.nonamepizza.ca/",
    "Jungle Jim's": "https://junglejims.ca/",
    "Jungle Jims": "https://junglejims.ca/",
    "Wing'N It": "https://wingnit.ca/",
    "Duke of Duckworth": "https://www.dukeofduckworth.com/",
    "Merchant Tavern": "https://www.themerchanttavern.ca/",
    "Piatto": "https://www.piattopizzeria.com/",
    "Piatto Restaurant": "https://www.piattopizzeria.com/",
    "Coffee Matters": "https://www.coffeematters.ca/",
    "Peter's Pizza": "https://www.peterspizza.ca/",
    "Christian's": "https://christianspub.com/",
    "Beavertails": "https://beavertails.com/",
}

# Name of the place -> its food, where OpenStreetMap does not say it. Only add what you are sure of.
MISSING_CUISINES = {
    "Acropolis Pizza": "pizza", "Adelaide Oyster House": "seafood", "Bagel Cafe": "breakfast",
    "Black Cat Pizzeria": "pizza", "Ches's Fish and Chips": "fish_and_chips", "Cora's": "breakfast",
    "Downtown Pizza": "pizza", "Fat Bastard Burrito": "mexican", "Five Guys": "burger;fries",
    "Greco Pizza": "pizza", "Jungle Jim's": "burger;american", "Jungle Jims": "burger;american",
    "Just Fries": "fries", "Mary Browns": "chicken", "Mr. Souvlaki": "greek", "Parkside Pizza": "pizza",
    "Piatto": "pizza", "Smoke's Poutine": "poutine", "Sushi Maki": "sushi",
    "Sweet Rock Ice Cream & Aunt Sarah's Chocolate Shop": "ice_cream;chocolate",
    "The Sprout Restaurant": "vegetarian", "Wing'N It": "wings", "Ziggy Peelgood": "fries",
    "Newfoundland Chocolate Company": "chocolate", "Rocky Mountain Chocolate Factory": "chocolate",
    "Freak Lunchbox": "candy", "The Candy Corner": "candy",
}

# Moved or replaced. The new places are in EXTRA_PLACES.
REMOVED_PLACES = {
    "Hungry Heart",  # moved from Military Road to Charter Avenue
    "Portobello's Restaurant",  # VU Resto & Bar is at this address now
}

# Places that OpenStreetMap does not have, written like its own tags
EXTRA_PLACES = [
    {
        "lat": 47.58645, "lon": -52.69138,
        "tags": {
            "name": "Hungry Heart", "amenity": "cafe", "cuisine": "breakfast;sandwich",
            "addr:housenumber": "77", "addr:street": "Charter Avenue",
            "website": "https://www.hungryheartcafe.ca/",
        },
    },
    {
        "lat": 47.56938, "lon": -52.70142,
        "tags": {
            "name": "VU Resto & Bar", "amenity": "restaurant", "cuisine": "seafood",
            "addr:housenumber": "115", "addr:street": "Duckworth Street",
            "phone": "+1-709-552-1635", "website": "https://www.vustjohns.ca/",
        },
    },
    {
        "lat": 47.55903, "lon": -52.71285,
        "tags": {
            "name": "Haveli Restaurant", "amenity": "restaurant", "cuisine": "indian;pakistani",
            "addr:housenumber": "11", "addr:street": "Waldegrave Street",
            "website": "https://www.havelirestaurantnl.ca/",
        },
    },
    {
        "lat": 47.61880, "lon": -52.71945,
        "tags": {
            "name": "Sushi Island", "amenity": "restaurant", "cuisine": "sushi;japanese",
            "addr:housenumber": "50", "addr:street": "White Rose Drive",
        },
    },
]
