# Roadmap

What changed, when, and why. Newest first.

---

### 2026-12-28 15:26 · Show only basic facts of each place, without menus

- **What:** The website is now only the files in `site/`. Each place has a card with its name, what
  it is, address, hours, phone and website. The Flask server, the menu readers and their tests are
  gone. `tools/update_places.py` writes a short description for each place, and adds the nearest
  street when OpenStreetMap has no address. The name changed from Menu Map to Food Map.
- **Why:** The user wanted simpler logic: all places with their basic facts, and no reading of
  menus. Without menus no server is needed, so the site can be a free static site on Render.
  The menu version is still in the Git history.

### 2026-12-28 15:06 · Show all places to eat, not only 12 restaurants

- **What:** The map now has 377 places from OpenStreetMap (`menu_map/places.json`, made by
  `tools/update_places.py`), and 36 live menus instead of 12 (`menu_map/menu_sources.py`, used by
  57 places). New readers: `dish_cards.py` for pages with a box for each dish, and
  `menu_documents.py` for PDF files. Pins show food photos or small pictures of the kind of food.
- **Why:** The user said 12 restaurants are far too few, prices do not matter, and as many places as
  possible should be visible. So the price filter and the price tags on the map are gone. Most
  places have no menu: their websites have none, or block programs, and we do not work around that.
  Several addresses in OpenStreetMap now belong to gambling sites. `tools/place_fixes.py` removes them.

### 2026-12-28 14:33 · Add the first version of St. John's Menu Map

- **What:** A Flask website with a map of 12 restaurants and their live menus, prices and photos.
  `menu_map/readers/` reads the websites, `static/js/` is the page, `render.yaml` is for Render.
- **Why:** The user wanted to see well-known restaurants that are not too expensive, with their
  menus of the day. It started as a desktop window, but the user chose a website on Render.
  No site lists all menus of the day, so each restaurant's own website is read. Delivery apps
  were left out on purpose, because they do not want to be read by programs. The pictures in the
  README show invented restaurants, because the real food photos belong to the restaurants.
