# St. John's Menu Map

A map of 12 well-known, fairly priced restaurants in St. John's, Newfoundland, with their live
menus, prices and photos. The menus come straight from the restaurants' own websites and
ordering pages.

![The list of restaurants beside the map, with a price tag on each place](docs/images/map.png)

A click on a price tag opens the menu:

![One menu with a lunch special, prices and pictures](docs/images/menu.png)

(The restaurants and dishes in these pictures are invented.)

## Use it

Double-click `Start Menu Map.bat`. The page opens at <http://127.0.0.1:5090/>.
You need [uv](https://docs.astral.sh/uv/), which installs Python and the packages.

- Each price tag on the map shows the middle price of a meal-sized dish. Click it for the menu.
- Search for a dish ("pad thai") in all menus at once, or set a highest price.
- **Today's specials and lunch** shows offers, lunch menus and dishes of the day.
- **Read again** gets the menu from the restaurant's website once more.

## Good to know

- A menu is kept for 30 minutes, then read again. "Read again" works once a minute.
- Restaurants rarely write today's soup on their website. "Soup of the Day" then has no name here.
- Hungry Heart and YellowBelly publish their menu only as a picture, so search cannot see inside it.
- Some websites have no photo for each dish. Then you see their general food photos, or none.
- The restaurant's own price is the right one. Prices are before tax.

## Put it on Render

1. The project must be in a GitHub repository.
2. On <https://dashboard.render.com> choose **New**, then **Blueprint**, and pick the repository.
   Render reads `render.yaml`.
3. Click **Apply**, and open the address that Render shows.

The free plan stops the server after 15 quiet minutes. The next visitor then waits about a minute.

## Add a restaurant

Add it to `menu_map/restaurants.py`. If its ordering page is from Menusifu
(`order.mealkeyway.com`) or Square Online (`square.site`), only its ids are needed. For other
websites, write a small function in `menu_map/readers/restaurant_pages.py`. Then run
`tools/check_live_menus.py`.

## For developers

How it works: [ARCHITECTURE.md](ARCHITECTURE.md).
All tests: `uv run python tests/run_tests.py`, or double-click `Run tests.bat`. They use
Microsoft Edge and invented menus, so they need no internet.

| Tool | Job |
| --- | --- |
| `tools/check_live_menus.py` | Reads all real menus and shows what it found |
| `tools/take_screenshots.py` | Takes pictures of the running page, to check how it looks |
| `tools/take_readme_pictures.py` | Takes the pictures in this README, with invented restaurants |

## License

The code has the [MIT license](LICENSE). Parts made by others:

- Map data and map pictures: [OpenStreetMap](https://www.openstreetmap.org/copyright)
  contributors, Open Database License (ODbL).
- [Leaflet](https://leafletjs.com), which draws the map: BSD 2-Clause license, in
  `static/vendor/leaflet/LICENSE.txt`.
- Menus, names and photos belong to the restaurants. They are not in this repository. This project
  has no connection to the restaurants.
