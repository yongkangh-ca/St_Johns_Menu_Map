"""Corrections by hand for the places of OpenStreetMap and Overture Maps. update_places.py uses them.

Better still: correct the place on https://www.openstreetmap.org, then remove the line here.
"""

# Dead addresses, or addresses that do not belong to the place, without "https://www.".
# tools/check_websites.py finds the dead ones. Checked in December 2026.
WRONG_WEBSITES = {
    # Now gambling or loan sites
    "chafeslanding.com", "flamingskillet.com", "noodlenami.ca", "luckysrestaurantnl.com", "badbonesramen.ca",
    "redpeppermongolian.com", "thefifthticket.com", "goldenphoenixbuffet.ca",
    # Dead
    "pinl.ca", "oppidanrestaurant.com", "newfoundpicnics.shop", "oicheentertainment.com", "flavoursindiancuisine.ca",
    "nlhhn.org", "twitter.com/extremepitahq", "restaurants.subway.com/canada/nl/st-john/240-prince-phillip-dr",
    "extremepita.com/view-all-locations",
    "chinchedbistro.com", "graciejoes.com", "manna.nf.ca", "partyongeorge.ca", "bigbitepita.ca",
    "caribbeancornernl.com", "desimealrestaurant.com", "pizza-supreme.business.site", "stjohns.gahan.ca",
    "indiagatenl.ca", "njskitchen.com", "quiznos.ca/home.aspx", "bitters.gsumun.ca", "starwoodhotels.com", "breens.ca",
    "brewerylane.com", "chessfishandchips.ca/home.html", "citylightrestaurant.ca", "classiccafeeast.com",
    "crepaulie.com", "placeweb.site", "exilestjohns.com", "fullhousechineserestaurant.com",
    "georgestowncafe.wordpress.com", "jkorean.webs.com", "jindragon.ca", "downtownstjohns.com/business/",
    "madcattercafe.com", "mohamed-ali.ca", "pjbillingtons.ca", "vpweb.ca", "shamrockcity.ca/", "wordplay.com",
    "smittys.ca/location/mount-pearl", "theluxus.ca", "tinkersicecream.ca", "toslow-nfld.square.site",
    "trapperjohns.com", "winsorsnacks.com", "food96.com", "locations.timhortons.ca/nl/",
    "locations.timhortons.ca/en/nl/st-johns/460-kenmount-rd", "locations.timhortons.ca/en/nl/st-johns/17-westerland-rd",
    # Pages about something else, or of somebody else
    "ksclcastlegar.net", "localcoinatm.com", "eatsupremepizza.com", "yp.ca", "pagesjaunes.ca", "georgestreetlive.ca",
    "food-24h.com", "g.page", "bit.ly", "near.tl", "doordash.com", "saltwire.com", "youtube.com",
    "aagrapevine.org",  # a magazine, not the bar
    "paradisebakery.com",  # a bakery in the United States
    "bellavista.ca", "georgetownpub.ca",
}

# The name in the data -> the name on the sign. It also joins the two names of one place.
BETTER_NAMES = {
    "A&W Canada": "A&W", "A&W Restaurants": "A&W", "McDonald's Canada": "McDonald's", "Starbucks Canada": "Starbucks",
    "Cora": "Cora's", "Georgetown Bakery": "Georgestown Bakery", "Old Town Pizzeria": "Old Town Pizza",
    "BistroFIVE15": "Bistro FIVE15", "Black Cat Pizza": "Black Cat Pizzeria", "Birdie": "Birdie on Water",
    "Breen's Deli and Convenience": "Breen's Deli", "CREPAULIE": "Crepaulie", "Carribean Corner": "Caribbean Corner",
    "Cora Breakfast and Lunch": "Cora's",
    "Dairy Queen Grill & Chill": "Dairy Queen", "Dairy Queen Grill and Chill": "Dairy Queen",
    "Domino's Pizza": "Domino's", "Estee Cafe Restaurant": "Estee Cafe", "Jungle Jims": "Jungle Jim's",
    "Jungle Jim's Eatery": "Jungle Jim's", "Lindt Chocolate Shop - Avalon Mall": "Lindt",
    "Leo's Fish and Chips": "Leo's Restaurant & Take-Out", "Mary Browns": "Mary Brown's",
    "Mary Brown's Chicken & Taters": "Mary Brown's", "Mcniven's Pub and Eatery": "McNiven's Pub and Eatery",
    "MeggsCakes | Foods & Events": "MeggsCakes", "New York Fries Avalon Mall": "New York Fries",
    "Rockhouse Bar": "The Rock House", "Smoke's Poutine": "Smoke's Poutinerie", "Sugar Momma's": "Sugar Mama's",
    "SpiceX: Blackmarsh Superette": "SpiceX", "Swiss Chalet Rotisserie & Grill": "Swiss Chalet",
    "St. John's Fish Exchange Kitchen and Wet Bar": "St. John's Fish Exchange",
    "St John's Fish Exchange": "St. John's Fish Exchange", "Tha\u00ef Express": "Thai Express",
    "Thai Express Restaurant St John's": "Thai Express", "Wing'n It": "Wing'N It", "Wing'n It Kenmount": "Wing'N It",
    "YellowBelly Brewery YYT": "YellowBelly Brewery (airport)", "Ziggy Peelgoods French Fries": "Ziggy Peelgoods",
    "Ziggy Peelgood": "Ziggy Peelgoods",
}

# Start of the name -> the website of the whole chain, for branches without a website of their own
CHAIN_WEBSITES = {
    "A&W": "https://web.aw.ca/",
    "Booster Juice": "https://boosterjuice.com/en-ca",
    "Burger King": "https://www.burgerking.ca/",
    "Ches": "https://www.chessfishandchips.ca/",
    "Cora's": "https://www.chezcora.com/",
    "Dairy Queen": "https://www.dairyqueen.com/en-ca/",
    "Domino's": "https://www.dominos.ca/",
    "Dooly's": "https://www.doolys.ca/",
    "Extreme Pita": "https://extremepita.com/",
    "Freshii": "https://freshii.com/",
    "Greco Pizza": "https://greco.ca/",
    "Jumping Bean": "https://www.jumpingbean.ca/",
    "KFC": "https://www.kfc.ca/",
    "Mary Brown's": "https://marybrowns.com/",
    "McDonald's": "https://www.mcdonalds.com/ca/en-ca.html",
    "Mezza Lebanese Kitchen": "https://www.ordermezza.com/",
    "Milestones": "https://milestonesrestaurants.com/",
    "Mr. Souvlaki": "https://mrsouvlaki.ca/",
    "Pizza Delight": "https://www.pizzadelight.com/",
    "Quiznos": "https://www.quiznos.ca/",
    "Rocket Bakery": "https://rocketfood.ca/",
    "Smitty's": "https://smittys.ca/",
    "Smoke's Poutinerie": "https://smokespoutinerie.com/",
    "Starbucks": "https://www.starbucks.ca/",
    "Subway": "https://www.subway.com/",
    "Sushi Island": "https://www.sushiisland.ca/",
    "Thai Express": "https://thaiexpress.ca/",
    "Tim Hortons": "https://www.timhortons.ca/",
    "West Side Charlies": "https://westsidecharlies.com/",
    "Wing'N It": "https://wingnit.ca/",
    "Ziggy Peelgoods": "https://ziggypeelgoods.com/",
}

# Name of the place -> its chain, when the branches have different names. tools/find_chains.py finds the others.
CHAIN_BY_NAME = {
    "Ches' Fish & Chips": "Ches's Fish and Chips",
    "Ches's Famous Fish & Chips": "Ches's Fish and Chips",
    "Coffee Matters Paradise": "Coffee Matters",
    "Cojones Tacos & Tequila": "Cojones",
    "Havali Express": "Haveli Restaurant",
    "Jumping Bean Cafe - Topsail Road": "Jumping Bean",
    "Jumping Bean Coffee": "Jumping Bean",
    "Newfoundland Chocolate Cafe": "Newfoundland Chocolate Company",
    "Piatto Restaurant": "Piatto",
    "Quesada Burritos & Tacos": "Quesada",
    "Rocket Bakery (Mount Pearl)": "Rocket Bakery",
    "Sun Sushi & Bubbled Tea": "Sun Sushi",
    "YellowBelly Brewery (airport)": "Yellowbelly Brewery",
    "YellowBelly Brewery and Public House": "Yellowbelly Brewery",
}

# Different owners with the same name
NOT_A_CHAIN = {"Red Pepper"}

# Name of the place -> its website. Checked by hand.
BETTER_WEBSITES = {
    "Adelaide Oyster House": "https://theadelaideoysterhouse.com/",
    "Bannerman Brewing Co.": "https://www.bannermanbrewing.com/",
    "Beavertails": "https://beavertails.com/",
    "Bibi Bistro": "https://bibibistro.com/",
    "Big Bite Pita": "https://www.facebook.com/p/Big-Bite-Pita-100089946012244/",
    "Birdie on Water": "https://www.facebook.com/profile.php?id=61558022470250",
    "Breen's Deli": "https://breensnl.com/",
    "Caribbean Corner": "https://www.facebook.com/sunnydaysCR/",
    "Casa Amigos Restaurant NL": "https://casaamigosrestaurant.ca/",
    "Celtic Hearth": "https://celtichearth.ca/",
    "Chinched Deli": "https://www.chinched.com/",
    "Christian's": "https://christianspub.com/",
    "Coffee Matters": "https://www.coffeematters.ca/",
    "Costco Food Court": "https://www.costco.ca/",
    "Duke of Duckworth": "https://www.dukeofduckworth.com/",
    "Exile Restaurant and Lounge": "https://jaghotel.ca/restaurant/exile-restaurant-lounge/",
    "Flavours Indian Cuisine": "https://www.facebook.com/flavoursindiancuisine.ca/",
    "Frugal Steins": "https://www.facebook.com/FrugalSteins/",
    "Jack's Restaurant": "https://www.opentable.ca/r/jacks-restaurant-capital-hotel-st-johns",
    "Jungle Jim's": "https://junglejims.ca/",
    "Karaoke Kops Party Bar": "https://www.facebook.com/KaraokeKops/",
    "Kenmount Restaurant": "https://www.facebook.com/Kenmount-Restaurant-100285601472311/",
    "MajesTea": "https://www.facebook.com/MajesTeaNL",
    "Mallard Cottage": "https://mallardcottage.ca/",
    "Manna Bakery": "https://mannabakery.ca/",
    "Merchant Tavern": "https://www.themerchanttavern.ca/",
    "No Name Pizza": "https://www.nonamepizza.ca/",
    "Oscars Eatery & Caf\u00e9": "https://oscars-eatery.com/",
    "Peaceful Loft": "https://www.facebook.com/pages/Peaceful-Loft/1518242515103337",
    "Peter's Pizza": "https://www.peterspizza.ca/",
    "Peters Pizza": "https://www.peterspizza.ca/",
    "Piatto": "https://www.piattopizzeria.com/",
    "Piatto Restaurant": "https://www.piattopizzeria.com/",
    "Pizza House": "https://pizzahousenl.ca/",
    "Portage": "https://www.portagenl.ca/",
    "Shamrock City Pub": "https://shamrockcity.ca/",
    "Ship Pub": "https://www.facebook.com/TheShipPubKitchen/",
    "SpiceX": "https://www.spicex.ca/",
    "Sugar Mama's": "https://sugarmamas.ca/",
    "Sun Sushi": "https://sunsushinl.com/",
    "Sundance bar and grill": "https://www.facebook.com/SundanceOnGeorge/",
    "Sweet Rock Ice Cream & Aunt Sarah's Chocolate Shop": "https://sweetrockicecream.ca/",
    "The Cove Climbing Caf\u00e9": "https://www.covebouldering.com/",
    "The Grounds": "https://murraysgardens.com/the-grounds-cafe/",
    "The Guv'nor Pub": "http://theguvnor.ca/dine/",
    "The Little Sparo": "https://www.thelittlesparo.com/",
    "The Rock House": "https://www.facebook.com/pages/The-Rockhouse/163047570378055",
    "Wild Horses Pub & Eatery": "https://www.facebook.com/wildhorsespub/",
    "YellowBelly Brewery and Public House": "https://www.yellowbellybrewery.com/",
}

# Name of the place -> its food, where OpenStreetMap does not say it. Only add what you are sure of.
MISSING_CUISINES = {
    "Acropolis Pizza": "pizza", "Adelaide Oyster House": "seafood", "Bagel Cafe": "breakfast",
    "Black Cat Pizzeria": "pizza", "Ches's Fish and Chips": "fish_and_chips", "Cora's": "breakfast",
    "Downtown Pizza": "pizza", "Fat Bastard Burrito": "mexican", "Five Guys": "burger;fries",
    "Greco Pizza": "pizza", "Jungle Jim's": "burger;american",
    "Just Fries": "fries", "Mary Brown's": "chicken", "Mr. Souvlaki": "greek", "Parkside Pizza": "pizza",
    "Piatto": "pizza", "Smoke's Poutinerie": "poutine", "Sushi Maki": "sushi",
    "Sweet Rock Ice Cream & Aunt Sarah's Chocolate Shop": "ice_cream;chocolate",
    "The Sprout Restaurant": "vegetarian", "Wing'N It": "wings", "Ziggy Peelgoods": "fries",
    "Newfoundland Chocolate Company": "chocolate", "Rocky Mountain Chocolate Factory": "chocolate",
    "Annie's Wine Bar": "wine", "Burger King": "burger", "Domino's": "pizza", "Dairy Queen": "ice_cream;burger",
    "McDonald's": "burger", "KFC": "chicken", "Swiss Chalet": "chicken", "Pita Pit": "pita", "Extreme Pita": "pita",
    "New York Fries": "fries;poutine", "Pretzelmaker": "pretzels", "Taco Bell": "tex-mex", "Subway": "sandwich",
    "The Nacho Shoppe": "nachos", "Portage": "canadian", "Merchant Tavern": "canadian", "Rabble": "canadian",
    "Bergs Famous Ice Cream": "ice_cream", "Capt Submarine Paradise": "sandwich", "City Light Buffet": "chinese",
    "Flavours Indian Cuisine": "indian", "Havali Express": "indian", "Jack's Restaurant": "seafood;steak_house",
    "Manchu Wok": "chinese", "Rustler's": "regional", "St. John's Fish Exchange": "seafood",
    "Freak Lunchbox": "candy", "The Candy Corner": "candy",
}

# Closed, moved, the same place under another name, or not a place to eat. Write the name as in the data,
# or "name, address" for one branch only. New places are in EXTRA_PLACES.
REMOVED_PLACES = {
    # Closed or moved
    "Breen's Deli", "Breen's Deli and Convenience", "Elixir Bar & Lounge", "Georgestown Cafe and Bookshelf",
    "Humphreys Restaurant and Pub", "Lucky's", "PJ Billington's", "Peter's Pizza, 405 Torbay Road", "Sugar Momma's",
    "Bianca", "Curry Delight", "Chinched", "Chinched Bistro", "Gahan House", "Hungry Heart", "Hungry Heart Cafe",
    "Portobello's Restaurant",
    "Rumpelstiltskin's", "Saltwater, 284 Duckworth Street",
    # The same place under another name
    "Dairy Queen, 48 Kenmount Road Unit 6A, Avalon Mall",
    "Dairy Queen Grill & Chill, 48 Kenmount Road Unit 6A, Avalon Mall", "Peter's Pizza Restaurant & Lounge",
    "The Pantry (Autism Society Foundation Room)", "BeaverTails Newfoundland", "Marys Diner", "Shamrock City",
    "Tim Hortons, Arrivals Level: St. John's International Airport, 80 Airport Terminal Access Road",
    "YellowBelly Brewery and Public House, St. John\u2019s International Airport",
    # Not a place to eat, or not here
    "Brewery Lane", "The Cotton Club",
    "A\u00e7a\u00ed Central Milford", "Beachy Cove Breakfast Club", "Bye bye", "Canada Bread Atlantic",
    "Clay Cafe Avalon",
    "Doggo's Barkery & Bistro", "KFC, 5 Roe Avenue", "Labatt Breweries", "Oceanic - Portugal Cove", "R. Gushue Hall",
    "Weston' s Bakery",
}

# Places that are missing in both collections, or wrong there, written like the tags of OpenStreetMap.
# Many come from the member list of https://downtownstjohns.com.
EXTRA_PLACES = [
    {
        "lat": 47.60005, "lon": -52.69566,
        "tags": {
            "name": "Breen's Deli", "shop": "deli", "cuisine": "sandwich",
            "addr:housenumber": "326", "addr:street": "Logy Bay Road",
            "phone": "+1-709-726-2202", "website": "https://breensnl.com/",
        },
    },
    {
        "lat": 47.60119, "lon": -52.71267,
        "tags": {
            "name": "Peter's Pizza", "amenity": "restaurant", "cuisine": "pizza",
            "addr:housenumber": "300", "addr:street": "Torbay Road",
            "phone": "+1-709-738-8888", "website": "https://www.peterspizza.ca/",
        },
    },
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
    {
        "lat": 47.56608, "lon": -52.70529,
        "tags": {
            "name": "Annie's Wine Bar", "amenity": "bar", "cuisine": "wine",
            "addr:street": "140 Water Street", "website": "https://www.instagram.com/annieswinebar/",
        },
    },
    {
        "lat": 47.5667, "lon": -52.70403,
        "tags": {
            "name": "Barrio Legado", "amenity": "restaurant", "cuisine": "latin_american",
            "addr:street": "95 Water Street", "phone": "+1-709-808-0549", "website": "https://www.facebook.com/barriolegadonl/",
        },
    },
    {
        "lat": 47.56145, "lon": -52.71017,
        "tags": {
            "name": "Blue on Water", "amenity": "restaurant", "cuisine": "seafood",
            "addr:street": "319 Water Street", "phone": "+1-709-754-2583", "website": "https://blueonwater.com/",
        },
    },
    {
        "lat": 47.56015, "lon": -52.71062,
        "tags": {
            "name": "Boreal Cafe", "amenity": "cafe", "cuisine": "coffee_shop",
            "addr:street": "351 Water Street",
        },
    },
    {
        "lat": 47.56158, "lon": -52.71077,
        "tags": {
            "name": "Club V", "amenity": "bar", "addr:street": "15 George Street",
            "phone": "+1-709-738-1113",
        },
    },
    {
        "lat": 47.56695, "lon": -52.70429,
        "tags": {
            "name": "Cookies Shop Cafe", "amenity": "bakery", "cuisine": "cookies;coffee_shop",
            "addr:street": "110 Water Street", "website": "https://www.instagram.com/cookies_shop_cafe",
        },
    },
    {
        "lat": 47.57022, "lon": -52.70056,
        "tags": {
            "name": "Craig's Cookies", "amenity": "bakery", "cuisine": "cookies",
            "addr:street": "83 Duckworth Street", "phone": "+1-709-237-1177", "website": "https://craigscookies.com/",
        },
    },
    {
        "lat": 47.56768, "lon": -52.70316,
        "tags": {
            "name": "Crow's Nest Officers' Club", "amenity": "bar", "addr:street": "88 Water Street",
            "phone": "+1-709-753-6927", "website": "https://crowsnestnl.ca/",
        },
    },
    {
        "lat": 47.56239, "lon": -52.71,
        "tags": {
            "name": "Flo Lounge", "amenity": "bar", "addr:street": "2 George Street",
            "phone": "+1-709-351-2183",
        },
    },
    {
        "lat": 47.56926, "lon": -52.70202,
        "tags": {
            "name": "Gian's Kitchen", "amenity": "restaurant", "cuisine": "sushi",
            "addr:street": "131 Duckworth Street", "phone": "+1-709-722-6636", "website": "https://www.instagram.com/bakedsushibygian/",
        },
    },
    {
        "lat": 47.56278, "lon": -52.70862,
        "tags": {
            "name": "Homage", "amenity": "cafe", "cuisine": "coffee_shop",
            "addr:street": "260 Water Street", "website": "https://www.instagram.com/homage_st.johns/",
        },
    },
    {
        "lat": 47.55827, "lon": -52.71256,
        "tags": {
            "name": "JAG Java", "amenity": "cafe", "cuisine": "coffee_shop",
            "addr:street": "115 George Street West", "phone": "+1-844-564-1524", "website": "https://jaghotel.ca/restaurant/jag-java/",
        },
    },
    {
        "lat": 47.55827, "lon": -52.71256,
        "tags": {
            "name": "Mojo Lounge", "amenity": "bar", "cuisine": "cocktails",
            "addr:street": "115 George Street West", "phone": "+1-844-564-1524", "website": "https://jaghotel.ca/restaurant/mojo-lounge/",
        },
    },
    {
        "lat": 47.55827, "lon": -52.71256,
        "tags": {
            "name": "Zimmy's", "amenity": "bar", "cuisine": "cocktails",
            "addr:street": "115 George Street West", "website": "https://jaghotel.ca/restaurant/zimmys-lounge/",
        },
    },
    {
        "lat": 47.56236, "lon": -52.71009,
        "tags": {
            "name": "Karaoke Kops Party Bar", "amenity": "bar", "addr:street": "6 George Street",
            "phone": "+1-709-747-5677",
        },
    },
    {
        "lat": 47.5624, "lon": -52.7103,
        "tags": {
            "name": "Loft 709 on George", "amenity": "bar", "addr:street": "377 Duckworth Street",
            "phone": "+1-709-351-2183",
        },
    },
    {
        "lat": 47.55764, "lon": -52.71774,
        "tags": {
            "name": "Merrywood Supper Club", "amenity": "restaurant", "addr:street": "87 Springdale Street",
            "website": "https://www.merrywoodsupperclub.ca/",
        },
    },
    {
        "lat": 47.55223, "lon": -52.77357,
        "tags": {
            "name": "Moxies", "amenity": "restaurant", "cuisine": "canadian",
            "addr:street": "227 Kenmount Road", "website": "https://moxies.ca/restaurants/stjohns/",
        },
    },
    {
        "lat": 47.50263, "lon": -52.81152,
        "tags": {
            "name": "O Sushi", "amenity": "restaurant", "cuisine": "sushi",
            "addr:street": "160 Old Placentia Road", "addr:city": "Mount Pearl", "website": "https://www.osushinl.com/",
        },
    },
    {
        "lat": 47.56683, "lon": -52.70502,
        "tags": {
            "name": "On the Rocks Fusion Restaurant", "amenity": "restaurant", "cuisine": "indian",
            "addr:street": "177 Duckworth Street", "phone": "+1-709-552-2255", "website": "https://www.facebook.com/profile.php?id=61564004705314",
        },
    },
    {
        "lat": 47.56393, "lon": -52.70721,
        "tags": {
            "name": "Rabble", "amenity": "restaurant", "cuisine": "canadian",
            "addr:street": "201 Water Street", "phone": "+1-709-808-0136", "website": "https://www.instagram.com/rabble_yyt/",
        },
    },
    {
        "lat": 47.56158, "lon": -52.71091,
        "tags": {
            "name": "Sal's Pizza", "amenity": "restaurant", "cuisine": "pizza",
            "addr:street": "George Street", "phone": "+1-709-579-1240",
        },
    },
    {
        "lat": 47.56085, "lon": -52.71085,
        "tags": {
            "name": "Snow White Laundry", "amenity": "restaurant", "addr:street": "281 Water Street",
            "phone": "+1-709-728-9155", "website": "https://www.snowwhitelaundry.co/",
        },
    },
    {
        "lat": 47.57022, "lon": -52.70056,
        "tags": {
            "name": "Thai Aroma", "amenity": "restaurant", "cuisine": "thai",
            "addr:street": "83 Duckworth Street", "phone": "+1-709-579-3383", "website": "https://www.facebook.com/Thaiaromastjohns",
        },
    },
    {
        "lat": 47.56188, "lon": -52.709,
        "tags": {
            "name": "The Barrel Thief", "amenity": "restaurant", "addr:street": "5 Beck's Cove",
            "phone": "+1-709-808-0477", "website": "https://thebarrelthief.ca/",
        },
    },
    {
        "lat": 47.55703, "lon": -52.71481,
        "tags": {
            "name": "The Cannery Kitchen & Social", "amenity": "restaurant", "cuisine": "seafood",
            "addr:street": "150 New Gower Street", "phone": "+1-709-383-1319", "website": "https://www.cannerysocial.com/st-johns",
        },
    },
    {
        "lat": 47.56213, "lon": -52.71013,
        "tags": {
            "name": "Undertow", "amenity": "bar", "addr:street": "5 George Street",
            "website": "https://www.instagram.com/undertowyyt/",
        },
    },
    {
        "lat": 47.52723, "lon": -52.82127,
        "tags": {
            "name": "JACOBEAN Craft Chocolate", "amenity": "confectionery", "cuisine": "chocolate",
            "addr:street": "1147 Topsail Road", "addr:city": "Mount Pearl", "website": "https://jacobeanchocolate.com/",
        },
    },
    {
        "lat": 47.56876, "lon": -52.70847,
        "tags": {
            "name": "Stella's Brasserie", "amenity": "restaurant", "addr:street": "142 Military Road",
            "website": "https://www.instagram.com/StellasBrasserie",
        },
    },
    {
        "lat": 47.57851, "lon": -52.74372,
        "tags": {
            "name": "The Postmaster's Garden Cafe", "amenity": "cafe", "addr:street": "306 Mount Scio Road",
            "website": "https://www.postmastershouse.com/cafe",
        },
    },
    {
        "lat": 47.51735, "lon": -52.77044,
        "tags": {
            "name": "Lester's Farm Chalet", "amenity": "restaurant", "cuisine": "breakfast",
            "addr:street": "173 Brookfield Road", "website": "https://www.lestersfamilyfarm.ca/",
        },
    },
]
