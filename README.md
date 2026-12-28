# St. John's Food Map

A map of about 630 places to eat and drink in and around St. John's, Newfoundland: restaurants,
fast food, cafes, bakeries, pubs and bars. Each place shows its name, what it is, its address, and
its opening hours, phone number and website when they are known.

![The list of places beside the map, with the card of one place open](docs/images/map.png)

(The places in this picture are invented.)

## Use it

Double-click `Start Food Map.bat`. The page opens at <http://127.0.0.1:5090/>.
You need [uv](https://docs.astral.sh/uv/), which installs Python.

- The colour of a pin is the kind of place, its picture is the food. Zoom in to see the names.
- The list shows the places in the part of the map you see. Search looks everywhere: for a name,
  a kind of food or a street.
- Click a name or a pin to open the place on the map.

## Good to know

The places come from two free collections: OpenStreetMap, which volunteers write, and Overture Maps.
A place can be closed or missing, and many have no opening hours. A place without a website of its own
links to its Facebook or Instagram page. About 30 places have none that we could find. "Near Water Street" means that only the nearest street
is known. Correct a place on [openstreetmap.org](https://www.openstreetmap.org), then run
`uv run python tools/update_places.py`.

## Put it on Render

1. On <https://dashboard.render.com> choose **New**, then **Blueprint**, and pick this repository.
   Render reads `render.yaml`.
2. Click **Apply**, and open the address that Render shows.

It is a static site (only files, no server program), so it is free and never goes to sleep.

## For developers

How it works: [ARCHITECTURE.md](ARCHITECTURE.md).
All tests: `uv run python tests/run_tests.py`, or double-click `Run tests.bat`. They use
Microsoft Edge and need no internet.

| Tool | Job |
| --- | --- |
| `tools/start_site.py` | Shows the website on this computer |
| `tools/update_places.py` | Downloads all places into `site/places.json` |
| `tools/overture_places.py` | Reads Overture Maps, used by `update_places.py` |
| `tools/merge_places.py` | Joins the two collections, used by `update_places.py` |
| `tools/check_websites.py` | Opens the website of every place, and lists dead and strange ones |
| `tools/place_fixes.py` | Corrections by hand, used by `update_places.py` |
| `tools/take_pictures.py` | Takes pictures of the page, to check it or for this README |
| `tools/example_places.py` | Invented places for the tests and the README picture |

## License

The code has the [MIT license](LICENSE). Parts made by others:

- The places (`site/places.json`), map data and map pictures:
  [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, Open Database License (ODbL).
- More places, phone numbers and websites: [Overture Maps Foundation](https://overturemaps.org),
  mostly CDLA-Permissive-2.0 ([sources and licenses](https://docs.overturemaps.org/attribution/)).
- [Leaflet](https://leafletjs.com), which draws the map: BSD 2-Clause license, in
  `site/vendor/leaflet/LICENSE.txt`.
