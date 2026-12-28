# Roadmap

What changed, when, and why. Newest first.

---

### 2026-12-28 20:02 · Restyle the page after Jellybean Row

- **What:** New look in `site/css/site.css`: a yellow header with the painted houses of St. John's
  (`site/images/houses.svg`), one house colour for each kind of place, checkboxes in coloured frames,
  links as buttons, larger zoom buttons. Drawn icons (a small icon font in `site/vendor/fonts/`)
  replace the emoji. `tools/update_icon_font.py` makes the font, `tests/test_icon_font.py` checks it.
- **Why:** The user asked for a more beautiful page. Emoji look different on every device and were hard to
  see in small pins. The fonts are in the project because the page may load nothing from other sites.
  The download grew from 93 to 123 KB; the work on a phone stayed the same. No dark look: the map
  pictures are always light. The colour test now checks the background, because pins are filled now.

### 2026-12-28 16:21 · Show each chain as one row, and load the list bit by bit

- **What:** The list starts with 20 rows and adds more while scrolling (`site/js/place_list.js`). All
  branches of a chain share one row, which opens them in the list and highlights them on the map.
  Each place has a new field `chain`, made by `tools/find_chains.py`. The food checkboxes start closed.
- **Why:** The user found the list too long, and chains like Tim Hortons (36 places) filled it. Now
  628 places need 417 rows. The pins appear in groups, because drawing them all at once made the
  page freeze longer on a phone.

### 2026-12-28 16:09 · Move the map and restaurant data into site/data

- **What:** `site/data/map/map.json` has the settings of the map, `site/data/restaurants/places.json`
  every place, and `site/data/restaurants/categories.json` the checkboxes. Each place now also has its
  `tags` (before: `cuisines`), `category` (before: `group`) and `foodCategories`.
  `site/data/README.md` explains every field. The page and the tools read the same files.
- **Why:** The user wanted the data in its own folder, with the tags and categories of each place.
  It is inside `site/` because Render publishes only that folder. The map pictures still come from
  OpenStreetMap: its rules do not allow downloading them in bulk.

### 2026-12-28 16:05 · Add checkboxes for 20 kinds of food

- **What:** Below the kinds of places there are now 20 kinds of food to tick, each with the number of
  places (`site/js/food_groups.js`). On a phone this part starts closed. A few places got their
  missing food, and every ice cream shop now counts as ice cream.
- **Why:** The user wanted more categories, because there are hundreds of restaurants. Places whose
  food is not known disappear while a food is ticked.

### 2026-12-28 15:58 · Add checkboxes, map edges and a phone speed test

- **What:** The map stops at the edges of the St. John's area (`site/js/map_view.js`). Checkboxes
  replace the buttons, so several kinds of places can be shown together. The list shows all places,
  not only those in the part of the map on the screen. `tools/measure_phone.py` measures the
  computing on a phone, and `tests/test_phone_speed.py` keeps it low. `tools/update_places.py` is
  split into smaller files, and the tests and tools share `tools/hidden_browser.py`.
- **Why:** The user could move the map to other countries, wanted to choose several kinds, did not
  want the list tied to the map, and asked for a phone test and tidier code. Cards are now made once:
  a search needs half the computing. Pins hide during a zoom, which makes zooming twice as light.

### 2026-12-28 15:47 · Add missing places and a website link for most of them

- **What:** 628 places instead of 377, and 596 of them now have a link to a website, Facebook or
  Instagram (91 before). The new ones come from Overture Maps (`tools/overture_places.py`), joined by
  `tools/merge_places.py`, and from a search by hand (`tools/place_fixes.py`).
  `tools/check_websites.py` opens every website and lists dead ones. Search now finds
  "No.4 Restaurant & Bar" with "number 4" or "#4".
- **Why:** The user missed some restaurants, could not find "number 4", and wanted a link for every
  place that has a website. Places that closed were removed. Many old addresses now
  belong to gambling or loan sites, so those are left out. 32 places have no link: we found none.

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
