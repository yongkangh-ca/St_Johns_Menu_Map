"""Opens the website of every place once, and lists the ones a person should look at.

    uv run python tools/check_websites.py

Add dead or wrong addresses to WRONG_WEBSITES in tools/place_fixes.py, then run update_places.py.
Facebook and Instagram are left out: they show programs only a login page.
"""

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.merge_places import is_social_page  # noqa: E402
from tools.update_places import PLACES_FILE  # noqa: E402

TIMEOUT_SECONDS = 15
CHECKS_AT_THE_SAME_TIME = 12
# These answers mean "no programs, please". People can still open the page.
ONLY_FOR_PEOPLE = {401, 403, 405, 406, 429, 503}
BROWSER_LANGUAGE = {"User-Agent": "StJohnsMenuMap/1.0 (checks links)", "Accept-Language": "en-CA"}
SUSPICIOUS_WORDS = re.compile(
    r"casino|slot (gacor|online)|online slots?|togel|sports betting|domain (is |name is )?for sale|buy this domain"
    r"|parked (free|domain)|site not found|account suspended|website (has )?expired|index of /",
    re.IGNORECASE,
)


def check_website(website: str) -> str:
    """Return what is wrong, or an empty text."""
    try:
        response = requests.get(website, headers=BROWSER_LANGUAGE, timeout=TIMEOUT_SECONDS)
    except requests.RequestException as error:
        return f"DEAD       {type(error).__name__}"
    if response.status_code in ONLY_FOR_PEOPLE:
        return ""
    if not response.ok:
        return f"DEAD       answer {response.status_code}"
    title = find_title(response.text)
    suspicious = SUSPICIOUS_WORDS.search(read_visible_text(response.text))
    if suspicious:
        return f"SUSPICIOUS '{suspicious[0]}', title: {title}"
    if find_domain(response.url) != find_domain(website):
        return f"MOVED      to {response.url}, title: {title}"
    return ""


def read_visible_text(page: str) -> str:
    """Without scripts and tags, because code is full of words that only look suspicious."""
    without_scripts = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.IGNORECASE | re.DOTALL)
    return re.sub(r"<[^>]+>", " ", without_scripts)


def find_title(page: str) -> str:
    found = re.search(r"<title[^>]*>(.*?)</title>", page, re.IGNORECASE | re.DOTALL)
    return " ".join(found[1].split())[:80] if found else ""


def find_domain(website: str) -> str:
    return ".".join((urlparse(website).hostname or "").split(".")[-2:])


def main() -> None:
    names_by_website: dict[str, str] = {}
    for place in json.loads(PLACES_FILE.read_text(encoding="utf-8")):
        if place["website"] and not is_social_page(place["website"]):
            names_by_website.setdefault(place["website"], place["name"])
    with ThreadPoolExecutor(CHECKS_AT_THE_SAME_TIME) as helpers:
        problems = list(helpers.map(check_website, names_by_website))
    for (website, name), problem in zip(names_by_website.items(), problems):
        if problem:
            print(f"{problem}\n           {name}: {website}")
    print(f"{len(names_by_website)} websites checked, {sum(map(bool, problems))} to look at.")


if __name__ == "__main__":
    main()
