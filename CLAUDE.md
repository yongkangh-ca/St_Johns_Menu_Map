# Notes for working on this project

- Read `ARCHITECTURE.md` first. A static website in `site/`: plain JavaScript modules, no build step.
- Python and packages are managed with **uv**: `uv run ...`, `uv add ...`, never `pip`.
- Every change must pass all tests: `uv run python tests/run_tests.py`. New tests go in
  `tests/test_*.py`. They must not use the internet.
- `site/data/README.md` explains the data. `site/data/restaurants/places.json` is made by
  `tools/update_places.py`. Correct it in `tools/place_fixes.py`.
  Then run `tools/check_websites.py`: it needs the internet and about a minute.
- After a change to the page, look at it with `tools/take_pictures.py`. The README picture comes
  from the same tool with `--readme`: invented places only.
- After you add an icon to `site/js/place_icons.js`, run `tools/update_icon_font.py`.
- After a change to the list or the map, compare `tools/measure_phone.py` before and after.
- The page has a strict Content-Security-Policy. Playwright's `wait_for_function` breaks on it.
- The page is public. Do not add private data to it.
- The hook in `.githooks/` runs the tests before a commit
  (`git config core.hooksPath .githooks`).
- Scratch work goes in `draft/` (git-ignored); reusable scripts go in `tools/`.
