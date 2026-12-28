"""Checks that the icon font has every icon of the page. A missing one shows as an empty box."""

from tools.update_icon_font import FONT_FILE, find_missing_letters, read_used_letters


def test_the_font_has_every_icon_of_the_page():
    assert read_used_letters()
    assert find_missing_letters(FONT_FILE.read_bytes()) == set()
