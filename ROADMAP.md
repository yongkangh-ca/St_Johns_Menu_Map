# Roadmap

What changed, when, and why. Newest first.

---

### 2026-12-28 14:33 · Add the first version of St. John's Menu Map

- **What:** A Flask website with a map of 12 restaurants and their live menus, prices and photos.
  `menu_map/readers/` reads the websites, `static/js/` is the page, `render.yaml` is for Render.
- **Why:** The user wanted to see well-known restaurants that are not too expensive, with their
  menus of the day. It started as a desktop window, but the user chose a website on Render.
  No site lists all menus of the day, so each restaurant's own website is read. Delivery apps
  were left out on purpose, because they do not want to be read by programs. The pictures in the
  README show invented restaurants, because the real food photos belong to the restaurants.
