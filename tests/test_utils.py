import pytest
from utils.file_utils import (
    get_suffixe,
    get_data_folder,
    load_app_ids,
    load_app_names,
    load_app_matches,
)
from utils.url_utils import get_steam_store_url, get_steam_illustration_url, get_steamdb_url


def test_get_suffixe_none():
    assert get_suffixe() == ""


def test_get_suffixe_mirror():
    assert get_suffixe(mirror_x=True) == ".x"


def test_get_suffixe_flip():
    assert get_suffixe(flip_y=True) == ".y"


def test_get_suffixe_both():
    assert get_suffixe(mirror_x=True, flip_y=True) == ".xy"


def test_get_suffixe_custom_separator():
    assert get_suffixe(mirror_x=True, separator="_") == "_x"


def test_get_data_folder():
    assert get_data_folder() == "data/"


def test_data_loaders_are_cached():
    assert load_app_ids() is load_app_ids()
    assert load_app_names() is load_app_names()
    assert load_app_matches() is load_app_matches()


def test_get_steam_store_url():
    url = get_steam_store_url(1091500)
    assert url == "https://store.steampowered.com/app/1091500/"


def test_get_steam_illustration_url():
    url = get_steam_illustration_url(1091500)
    assert "1091500" in url
    assert "library_600x900.jpg" in url


def test_get_steamdb_url():
    url = get_steamdb_url(1091500)
    assert url == "https://steamdb.info/app/1091500/"
