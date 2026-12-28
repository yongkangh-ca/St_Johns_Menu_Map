"""Reads every real menu now and prints what it found. Run it when a menu looks wrong.

    uv run python tools/check_live_menus.py           all menus
    uv run python tools/check_live_menus.py ches      one menu, with all its dishes

Ends with exit code 1 when a menu could not be read. This needs the internet, so it is
not part of the tests.
"""

import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
# Dish names can have signs that the old Windows code page cannot print
sys.stdout.reconfigure(encoding="utf-8")

from menu_map.menu_sources import MENU_SOURCES, MENU_SOURCES_BY_ID, MenuSource  # noqa: E402
from menu_map.menu_types import MenuReadError  # noqa: E402
from menu_map.place_list import load_places  # noqa: E402
from menu_map.readers import READERS  # noqa: E402


def read_or_get_error(source: MenuSource) -> list | str:
    try:
        return READERS[source.reader](source)
    except MenuReadError as error:
        return str(error)


def print_dishes(sections: list) -> None:
    for section in sections:
        served_when = section.serving_times.describe() if section.serving_times else ""
        print(f"\n  [{section.name}] special={section.is_special} {served_when}")
        for picture_url in section.menu_picture_urls:
            print(f"    picture {picture_url}")
        for document in section.documents:
            print(f"    PDF {document.title}: {document.url}")
        for dish in section.dishes:
            print(f"    {dish.price_text:<30} {dish.name} | {dish.description[:70]}")


def main() -> int:
    wanted_ids = sys.argv[1:]
    sources = [MENU_SOURCES_BY_ID[wanted_id] for wanted_id in wanted_ids] or MENU_SOURCES
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(read_or_get_error, sources))

    place_counts = Counter(place["menuId"] for place in load_places())
    failure_count = 0
    for source, result in zip(sources, results):
        if isinstance(result, str):
            failure_count += 1
            print(f"FAIL {source.id}: {result}")
            continue
        dishes = [dish for section in result for dish in section.dishes]
        photo_count = sum(bool(dish.image_url) for dish in dishes)
        photo_count += sum(len(section.photo_urls) for section in result)
        document_count = sum(len(section.documents) for section in result)
        picture_count = sum(len(section.menu_picture_urls) for section in result)
        print(
            f"OK   {source.id}: {len(result)} sections, {len(dishes)} dishes, "
            f"{photo_count} photos, {picture_count} menu pictures, {document_count} PDFs, "
            f"used by {place_counts[source.id]} places"
        )
        if wanted_ids:
            print_dishes(result)
    print(f"{len(sources) - failure_count} of {len(sources)} menus could be read.")
    return 1 if failure_count else 0


if __name__ == "__main__":
    sys.exit(main())
