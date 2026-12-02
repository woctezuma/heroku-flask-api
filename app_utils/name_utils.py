from typing import Any, Dict, List, Union

from app_utils.index_utils import (
    index_to_id,
    index_to_app,
    index_to_similar_apps,
)
from utils.file_utils import load_app_names


def name_to_index(name: str) -> int:
    app_names = load_app_names()
    return app_names.index(name)


def name_to_id(name: str) -> int:
    index = name_to_index(name)
    return index_to_id(index)


def name_to_app(name: str) -> Dict[str, Any]:
    index = name_to_index(name)
    return index_to_app(index)


def name_to_similar_apps(name: str, num_matches: Union[int, str] = -1, mirror_x: bool = False, flip_y: bool = False) -> List[Dict[str, Any]]:
    index = name_to_index(name)
    return index_to_similar_apps(index, num_matches, mirror_x=mirror_x, flip_y=flip_y)
