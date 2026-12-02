from typing import Any, Dict, Optional, Union

from utils.file_utils import get_suffixe


def get_heroku_endpoint(mirror_x: bool = False, flip_y: bool = False) -> str:
    endpoint = "render" + get_suffixe(mirror_x=mirror_x, flip_y=flip_y, separator="_")
    return endpoint


def get_query_url(id: Union[int, str], num_matches: Optional[Union[int, str]] = None, mirror_x: bool = False, flip_y: bool = False) -> str:
    heroku_endpoint = get_heroku_endpoint(mirror_x=mirror_x, flip_y=flip_y)
    url = f"/{heroku_endpoint}/{id}"

    if num_matches is not None:
        url += f"/{num_matches}"

    return url


def get_steam_store_url(id: Union[int, str]) -> str:
    return f"https://store.steampowered.com/app/{id}/"


def get_steam_illustration_url(id: Union[int, str]) -> str:
    return f"https://cdn.cloudflare.steamstatic.com/steam/apps/{id}/library_600x900.jpg"


def get_steamdb_url(id: Union[int, str]) -> str:
    return f"https://steamdb.info/app/{id}/"


def fill_in_link_url(
    app: Dict[str, Any], link_to_steam_store: bool = False, num_matches: Optional[Union[int, str]] = None, mirror_x: bool = False, flip_y: bool = False
) -> Dict[str, Any]:
    if link_to_steam_store:
        link_url = app["steam_store_url"]
    else:
        if num_matches is None:
            link_url = app["query_url"]
        else:
            link_url = get_query_url(
                app["id"], num_matches, mirror_x=mirror_x, flip_y=flip_y
            )

    app["link_url"] = link_url

    return app
