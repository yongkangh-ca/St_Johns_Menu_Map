# The data of the website

The page and the tools read these files. JSON files cannot have comments, so they are explained here.

## `map/map.json`: the map

| Name | Meaning |
| --- | --- |
| `centre`, `startZoom` | What the map shows first |
| `mostDetailedZoom` | How far a visitor can zoom in |
| `mapEdges` | Where the map ends. Larger than `placesArea`, with open sea in the east for wide screens |
| `placesArea` | Where `tools/update_places.py` looks for places |
| `pictures` | Where the map pictures come from, and whom to credit. The address is also in the `Content-Security-Policy` of `index.html` |

## `restaurants/places.json`: every place, one on each line

Made by `tools/update_places.py`. Do not change it by hand: the next update would undo it. Write
corrections in `tools/place_fixes.py`.

| Name | Meaning |
| --- | --- |
| `id` | A short name that no other place has |
| `name`, `description`, `address`, `phone`, `website` | What the card shows. Empty when not known |
| `category` | The kind of place, one `id` of `categories` in `categories.json` |
| `foodCategories` | The food checkboxes it belongs to. Can be several, or none |
| `chain` | The name of its chain, or empty. Places with the same chain share one row in the list |
| `tags` | The exact food words from OpenStreetMap, for example `italian_pizza` |
| `latitude`, `longitude` | The position on the map |
| `openingHours` | Written like OpenStreetMap does: `Mo-Sa 11:00-21:00` |

## `restaurants/categories.json`: the checkboxes

- `categories`: the kinds of places. Their colours are in `css/site.css`.
- `foodCategories`: the kinds of food. `tags` says which food words belong to each.

After a change here, run `uv run python tools/update_places.py`. It sorts the places again.
