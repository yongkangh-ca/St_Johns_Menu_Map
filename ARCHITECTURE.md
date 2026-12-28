# How the project is built

A static website: only files, no server program and no build step.

```
OpenStreetMap,
Overture Maps  -->  tools/update_places.py  -->  site/places.json  -->  the page in the browser
                    (by hand, a few times a year)
```

## The parts

| File or folder | Job |
| --- | --- |
| `site/` | The whole website. Render publishes this folder as it is |
| `site/places.json` | All places. Made by `tools/update_places.py`, never by hand |
| `site/js/main.js` | Loads the places, and decides which ones to show |
| `site/js/map_view.js` | The map and its pins |
| `site/js/place_card.js` | The card with the basic facts, used by the list and the map |
| `site/js/place_icons.js` | The small picture for each kind of food |
| `tools/overture_places.py` | Reads Overture Maps and writes its places like OpenStreetMap does |
| `tools/merge_places.py` | Joins both collections: finds the same place, fills its missing facts |
| `tools/place_fixes.py` | Corrections by hand: wrong websites, closed places, missing places |
| `tools/check_websites.py` | Opens every website, and lists the ones to look at |
| `tools/`, `tests/` | Helpers and tests (see README.md) |
| `render.yaml` | Tells Render to publish `site/` |

## One search, step by step

1. `main.js` compares the words with the name, description and address of every place.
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
- **Text from other people is not trusted.** The page adds it with `textContent`, never as HTML.
