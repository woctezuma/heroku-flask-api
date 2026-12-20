from functools import lru_cache
from typing import List, Union

import numpy as np
import numpy.typing as npt

from utils.disk_utils import get_json_ext, get_npy_ext, load_from_disk


def get_data_folder() -> str:
    return "data/"


@lru_cache(maxsize=None)
def load_app_ids(from_json: bool = False) -> List[int]:
    if from_json:
        file_ext = get_json_ext()
    else:
        file_ext = get_npy_ext()
    fname = get_data_folder() + "app_ids" + file_ext
    return [int(app_id) for app_id in load_from_disk(fname)]


@lru_cache(maxsize=None)
def load_app_names() -> List[str]:
    fname = get_data_folder() + "app_names" + get_json_ext()
    return load_from_disk(fname)


def get_suffixe(mirror_x: bool = False, flip_y: bool = False, separator: str = ".") -> str:
    suffixe = ""
    if mirror_x:
        suffixe += "x"
    if flip_y:
        suffixe += "y"
    if len(suffixe) > 0:
        suffixe = separator + suffixe
    return suffixe


@lru_cache(maxsize=None)
def load_app_matches(mirror_x: bool = False, flip_y: bool = False) -> npt.NDArray[np.int64]:
    suffixe = get_suffixe(mirror_x=mirror_x, flip_y=flip_y)
    fname = get_data_folder() + "matches_faiss" + suffixe + get_npy_ext()
    return load_from_disk(fname)
