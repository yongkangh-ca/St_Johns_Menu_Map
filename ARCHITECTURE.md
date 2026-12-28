# How the project is built

A static website: only files, no server program and no build step.

```
OpenStreetMap,
Overture Maps  -->  tools/update_places.py  -->  site/data/  -->  the page in the browser
                    (by hand, a few times a year)
```

## The parts

| File or folder | Job |
| --- | --- |
| `site/` | The whole website. Render publishes this folder as it is |
| `site/data/map/map.json` | Settings of the map: start, edges, where the pictures come from |
| `site/data/restaurants/places.json` | All places with their category, food categories and tags. Made by `tools/update_places.py` |
| `site/data/restaurants/categories.json` | The checkboxes, and which tags belong to each food |
| `site/data/README.md` | Explains every field of these files |
| `site/js/main.js` | Loads the data, and decides which places to show |
| `site/js/map_view.js` | The map and its pins |
| `site/js/place_card.js` | The card with the basic facts, used by the list and the map |
| `site/js/place_icons.js` | The small picture for each kind of food |
| `tools/update_places.py` | Runs the whole download, step by step. Uses the next seven files |
| `tools/data_files.py` | Reads and writes the files in `site/data/` |
| `tools/describe_place.py` | Turns the tags of OpenStreetMap into the facts on a card |
| `tools/nearest_street.py` | Finds a street for places without an address |
| `tools/distance.py` | Distances in metres |
| `tools/overture_places.py` | Reads Overture Maps and writes its places like OpenStreetMap does |
| `tools/merge_places.py` | Joins both collections: finds the same place, fills its missing facts |
| `tools/place_fixes.py` | Corrections by hand: wrong websites, closed places, missing places |
| `tools/check_websites.py` | Opens every website, and lists the ones to look at |
| `tools/hidden_browser.py` | Opens the page in a hidden browser, for the tests, pictures and measuring |
| `tools/measure_phone.py` | Measures the computing on a phone. `tests/test_phone_speed.py` sets the limits |
| `tools/`, `tests/` | Helpers and tests (see README.md) |
| `render.yaml` | Tells Render to publish `site/` |

## One search, step by step

1. `main.js` compares the ticked kinds and the words with the kind, name, description and address of every place.
2. `map_view.js` hides the other pins, and moves the map to the places that match.
3. `place_card.js` makes a card for each match. A click on its name opens the same card on the map.

## Decisions and rules

- **No menus.** An earlier version read live menus. It needed a server and one reader for each
  website, and those broke easily. It is in the Git history (commit `a041c50`).
- **Places are saved, not asked live.** They change slowly, and OpenStreetMap's servers are for everybody.
- **Addresses of closed restaurants are dangerous.** Some now belong to gambling sites. Run
  `tools/check_websites.py` after `update_places.py`, and add the bad ones to `place_fixes.py`.
- **OpenStreetMap wins, Overture fills the gaps.** Overture has more websites, but also many places
  that closed long ago. So a new place from it needs a high confidence (`SURE_ENOUGH`).
- **The data is inside `site/`.** Render publishes only this folder, and the page must be able to load it.
- **Two sets of checkboxes.** Every place has exactly one kind, and all kinds start ticked. A place can
  have several foods or none that we know, so no food ticked means everything.
- **The list does not follow the map.** It shows every place that matches the ticked kinds and the search.
- **The map has edges.** `mapEdges` in `map.json` is a little larger than the area of
  `update_places.py`. The farthest zoom depends on the screen: the area must always fill it.
- **Light enough for a phone.** Cards are made once and used again, the browser skips cards outside the
  screen (`content-visibility`), and pins are hidden during the zoom animation.
- **Text from other people is not trusted.** The page adds it with `textContent`, never as HTML.
