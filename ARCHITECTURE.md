# How the project is built

A small Flask server reads restaurant menus, and one web page shows them on a map.

```
browser                          server                               internet
static/js/main.js  -- asks -->  app.py
                                  menu_map/menu_store.py  (kept menus)
                                    menu_map/readers/...  -- read -->  restaurant's website
                   <-- JSON --
```

## The parts

| File or folder | Job |
| --- | --- |
| `app.py` | Web addresses, safety headers, start on this computer |
| `menu_map/restaurants.py` | The list of restaurants, and which reader each one needs |
| `menu_map/readers/` | One reader for each kind of menu website |
| `menu_map/menu_types.py` | `Dish` and `MenuSection`: the shape that every reader fills in |
| `menu_map/serving_times.py` | Is a lunch menu or an offer served right now, in Newfoundland time? |
| `menu_map/web_downloader.py` | The only file that talks to other websites |
| `menu_map/menu_store.py` | Keeps menus for 30 minutes, and handles websites that fail |
| `static/js/` | The page. `main.js` starts it; each other file draws or decides one thing |
| `render.yaml` | How Render installs and starts the server |

## One click, step by step

1. The page loads the list of restaurants, puts them on the map, and asks for all menus at once.
2. For each menu, `app.py` asks `MenuStore`. If the kept menu is older than 30 minutes, the
   store calls the restaurant's reader.
3. The reader downloads the website and returns a list of `MenuSection`.
4. The store adds "served now" and "today", puts today's sections first, and sends JSON.
5. `list_view.js` and `map_view.js` show the price. A click on it opens `menu_view.js`.

## Decisions and rules

- **Why a server?** A browser may not read other websites (CORS), so a static page cannot do this.
- **A reader raises `MenuReadError` when it finds nothing.** An empty menu would look like a
  closed restaurant. One broken reader never breaks the page.
- **Be polite to the restaurants.** One visitor or a hundred: each website is read at most once
  every 30 minutes, or once a minute with "Read again". We name ourselves in the User-Agent.
  Do not work around bot protection, and do not read delivery apps that forbid it.
- **Menu text is not trusted.** The page adds it with `textContent`, never as HTML.
- **No database.** The menus live in memory, so render.yaml must keep one worker.
- **Photos load straight from the restaurants' servers.** We do not copy them.
