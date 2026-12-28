# Notes for working on this project

- Read `ARCHITECTURE.md` first. Flask server, plain JavaScript modules, no build step.
- Python and packages are managed with **uv**: `uv run ...`, `uv add ...`, never `pip`.
- Every change must pass all tests: `uv run python tests/run_tests.py`. New tests go in
  `tests/test_*.py`. They must not use the internet: use `fake_internet` or `fake_reader`
  from `tests/conftest.py`.
- After a change to a reader, also run `uv run python tools/check_live_menus.py` (live check).
  Add a menu's id to see all its dishes.
- `menu_map/places.json` is made by `tools/update_places.py`. Correct it in `tools/place_fixes.py`.
- README pictures come from `tools/take_readme_pictures.py`: invented places only.
- After a change to the page, look at it with `tools/take_screenshots.py`.
- A reader must raise `MenuReadError` when it finds no dishes, never return an empty list.
- The page has a strict Content-Security-Policy. Playwright's `wait_for_function` breaks on it.
- The page is meant to be public on Render. Do not add private data to it.
- The hook in `.githooks/` runs the tests before a commit
  (`git config core.hooksPath .githooks`).
- Scratch work goes in `draft/` (git-ignored); reusable scripts go in `tools/`.
