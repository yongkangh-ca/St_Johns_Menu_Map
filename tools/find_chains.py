"""Finds the places that belong to the same chain, like all the A&W. update_places.py uses this file.

The list on the website shows a chain as one line, because the branches of a few chains would fill it.
"""

from collections import Counter, defaultdict

from tools.merge_places import find_main_words
from tools.place_fixes import CHAIN_BY_NAME, NOT_A_CHAIN

FEWEST_BRANCHES = 2


def add_chain_names(places: list[dict]) -> None:
    """Give every place a "chain": the name of its chain, or an empty text."""
    branches_by_key = defaultdict(list)
    for place in places:
        branches_by_key[make_chain_key(place)].append(place)
    for branches in branches_by_key.values():
        # The name that most branches have. When two are equally common, the shorter one.
        name_counts = Counter(find_chain_name(place) for place in branches)
        chain_name = min(name_counts, key=lambda name: (-name_counts[name], len(name)))
        is_chain = len(branches) >= FEWEST_BRANCHES and chain_name not in NOT_A_CHAIN
        for place in branches:
            place["chain"] = chain_name if is_chain else ""


def find_chain_name(place: dict) -> str:
    return CHAIN_BY_NAME.get(place["name"], place["name"])


def make_chain_key(place: dict) -> str:
    """Peter's Pizza and Peters Pizza get the same key."""
    return "".join(find_main_words(find_chain_name(place)))
