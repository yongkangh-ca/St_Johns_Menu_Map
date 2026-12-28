"""Shared by all tests: a fake internet, so no test ever asks a real restaurant's website."""

from collections.abc import Callable

import pytest

from menu_map import web_downloader
from menu_map.menu_types import MenuReadError


class FakeResponse:
    def __init__(self, answer: str | dict):
        self._answer = answer
        self.text = answer if isinstance(answer, str) else ""
        self.encoding = ""

    def json(self) -> dict:
        return self._answer


@pytest.fixture
def fake_internet(monkeypatch) -> dict[str, str | dict]:
    """Fill this dictionary: part of an address -> the page or JSON that it answers with."""
    answers: dict[str, str | dict] = {}

    def fake_download(url: str) -> FakeResponse:
        for part_of_address, answer in answers.items():
            if part_of_address in url:
                return FakeResponse(answer)
        raise MenuReadError("The restaurant's website did not answer.")

    monkeypatch.setattr(web_downloader, "_download", fake_download)
    return answers


@pytest.fixture
def fake_reader(monkeypatch) -> Callable:
    """Replace the reader of every restaurant with one function."""
    from menu_map import menu_store

    def use_reader(reader: Callable) -> None:
        for reader_name in menu_store.READERS:
            monkeypatch.setitem(menu_store.READERS, reader_name, reader)

    return use_reader
