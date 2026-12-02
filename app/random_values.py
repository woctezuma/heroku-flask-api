import random
from typing import Union

from utils.file_utils import load_app_ids, load_app_names


def get_random_index() -> int:
    app_ids = load_app_ids()
    return random.randrange(len(app_ids))


def get_random_id() -> Union[int, str]:
    app_ids = load_app_ids()
    return random.choice(app_ids)


def get_random_name() -> str:
    app_names = load_app_names()
    return random.choice(app_names)
