from typing import List, Union, Dict, Any

from app_utils.index_utils import (
    index_to_name,
    index_to_app,
    index_to_similar_apps,
)
from utils.file_utils import load_app_ids


def id_to_index(id: Union[int, str]) -> int:
    app_ids = load_app_ids()
    return app_ids.index(int(id))


def id_to_name(id: Union[int, str]) -> str:
    index = id_to_index(id)
    return index_to_name(index)


def id_to_app(id: Union[int, str]) -> Dict[str, Any]:
    index = id_to_index(id)
    return index_to_app(index)


def id_to_similar_apps(id: Union[int, str], num_matches: Union[int, str] = -1, mirror_x: bool = False, flip_y: bool = False) -> List[Dict[str, Any]]:
    index = id_to_index(id)
    return index_to_similar_apps(index, num_matches, mirror_x=mirror_x, flip_y=flip_y)
