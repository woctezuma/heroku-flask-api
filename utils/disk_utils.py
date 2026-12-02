import json
from typing import Any

import numpy as np
import numpy.typing as npt


def get_json_ext() -> str:
    return '.json'


def get_npy_ext() -> str:
    return '.npy'


def load_json(fname: str) -> Any:
    with open(fname, 'r') as f:
        data = json.load(f)
    return data


def load_npy(fname: str) -> npt.NDArray[np.int64]:
    return np.load(fname)


def load_from_disk(fname: str) -> Any:
    if fname.endswith(get_json_ext()):
        data = load_json(fname)
    elif fname.endswith(get_npy_ext()):
        data = load_npy(fname)
    else:
        data = None
    return data
