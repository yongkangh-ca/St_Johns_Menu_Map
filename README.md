# St. John's Menu Map

A map of about 380 places to eat and drink in and around St. John's, Newfoundland: restaurants,
fast food, cafes, bakeries, pubs and bars. 36 live menus, for 57 of the places, come straight from
the restaurants' own websites, with prices and photos where the website has them.

![The list of places beside the map, with a round pin on each place](docs/images/map.png)

A click on a pin opens the place and its menu:

![One menu with a lunch special, prices and pictures](docs/images/menu.png)

(The places and dishes in these pictures are invented.)

## Use it

Double-click `Start Menu Map.bat`. The page opens at <http://127.0.0.1:5090/>.
You need [uv](https://docs.astral.sh/uv/), which installs Python and the packages.

- Yellow pins have a menu, and a food photo when we found one. White pins show the kind of food.
  Zoom in to see the names, zoom out to see all places as dots.
- The list shows the places in the part of the map you see.
- Search for a place, a kind of food, a street or a dish ("pad thai"), everywhere at once.
- **Specials and lunch today** shows offers, lunch menus and dishes of the day.
- **Read again** gets the menu from the restaurant's website once more.

## Good to know

- A menu is kept for 30 minutes, then read again. "Read again" works once a minute.
- Most places have no menu here: they have no website, or it does not let programs read it.
  Then you see the address, phone number and opening hours, and a link to search for the menu.
- Restaurants rarely write today's soup on their website. "Soup of the Day" then has no name here.
- Some menus are only pictures or PDF files, so search cannot see inside them.
- Some chains show no prices on their website, or the same prices for the whole country.
- The places come from OpenStreetMap, which volunteers write. A place can be closed or missing.
  Correct it on [openstreetmap.org](https://www.openstreetmap.org), then run `tools/update_places.py`.
- The restaurant's own price is the right one. Prices are before tax.

## Put it on Render

1. The project must be in a GitHub repository.
2. On <https://dashboard.render.com> choose **New**, then **Blueprint**, and pick the repository.
   Render reads `render.yaml`.
3. Click **Apply**, and open the address that Render shows.

The free plan stops the server after 15 quiet minutes. The next visitor then waits about a minute.

## Add a menu

Add it to `menu_map/menu_sources.py`, with the name of the place as in `menu_map/places.json`:

- An ordering page from Menusifu (`order.mealkeyway.com`) or Square Online (`square.site`):
  only its ids are needed.
- A page where each dish has a box of its own: the reader `dish_cards`, with CSS selectors.
- PDF files or pictures: `menu_documents` or `menu_pictures`.
- Anything else: a small function in `menu_map/readers/restaurant_pages.py`.

Then run `tools/check_live_menus.py`.

## For developers

How it works: [ARCHITECTURE.md](ARCHITECTURE.md).
All tests: `uv run python tests/run_tests.py`, or double-click `Run tests.bat`. They use
Microsoft Edge and invented menus, so they need no internet.

| Tool | Job |
| --- | --- |
| `tools/check_live_menus.py` | Reads all real menus and shows what it found |
| `tools/update_places.py` | Downloads all places from OpenStreetMap into `places.json` |
| `tools/place_fixes.py` | Corrections by hand, used by `update_places.py` |
| `tools/take_screenshots.py` | Takes pictures of the running page, to check how it looks |
| `tools/take_readme_pictures.py` | Takes the pictures in this README, with invented places |

## License

The code has the [MIT license](LICENSE). Parts made by others:

- The places (`menu_map/places.json`), map data and map pictures: [OpenStreetMap](https://www.openstreetmap.org/copyright)
  contributors, Open Database License (ODbL).
- [Leaflet](https://leafletjs.com), which draws the map: BSD 2-Clause license, in
  `static/vendor/leaflet/LICENSE.txt`.
- Menus, names and photos belong to the restaurants. They are not in this repository. This project
  has no connection to the restaurants.
