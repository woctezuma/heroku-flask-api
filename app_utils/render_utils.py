from typing import Any, Dict, List, Tuple, Union

from app_utils.id_utils import id_to_app, id_to_similar_apps
from utils.url_utils import fill_in_link_url


def prepare_data_for_rendering(
    id: Union[int, str], num_matches: Union[int, str] = -1, link_to_steam_store: bool = False, mirror_x: bool = False, flip_y: bool = False
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    query_app = id_to_app(id)
    similar_apps = id_to_similar_apps(
        id, num_matches=num_matches, mirror_x=mirror_x, flip_y=flip_y
    )

    query_app = fill_in_link_url(
        query_app,
        link_to_steam_store=link_to_steam_store,
        num_matches=num_matches,
        mirror_x=mirror_x,
        flip_y=flip_y,
    )

    for i, app in enumerate(similar_apps):
        similar_apps[i] = fill_in_link_url(
            app,
            link_to_steam_store=link_to_steam_store,
            num_matches=num_matches,
            mirror_x=mirror_x,
            flip_y=flip_y,
        )

    return query_app, similar_apps
