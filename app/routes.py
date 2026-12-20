from typing import Optional, Union

from flask import jsonify, request, render_template, Response, abort
from flask import send_from_directory
from werkzeug.exceptions import BadRequest, NotFound

from app import app, cache
from app.default_values import (
    get_default_index,
    get_default_id,
    get_default_name,
    get_default_num_matches,
    get_default_num_matches_to_display,
    get_default_width,
    get_default_height,
    get_max_num_matches,
)
from app.random_values import get_random_id
from app_utils.id_utils import id_to_index, id_to_name, id_to_app, id_to_similar_apps
from app_utils.index_utils import (
    index_to_id,
    index_to_name,
    index_to_app,
    index_to_matches,
    index_to_similar_apps,
)
from app_utils.name_utils import (
    name_to_index,
    name_to_id,
    name_to_app,
    name_to_similar_apps,
)
from app_utils.render_utils import prepare_data_for_rendering
from utils.file_utils import load_app_ids


TRUE_VALUES = {"1", "true", "yes", "on"}
FALSE_VALUES = {"0", "false", "no", "off", ""}


def validate_id(id: str) -> bool:
    try:
        int(id)
        return True
    except (ValueError, TypeError):
        return False


def validate_index(index: str) -> bool:
    try:
        return 0 <= int(index) < len(load_app_ids())
    except (ValueError, TypeError):
        return False


def validate_num_matches(num_matches: str) -> bool:
    try:
        value = int(num_matches)
        return value == -1 or 0 <= value <= get_max_num_matches()
    except (ValueError, TypeError):
        return False


def parse_bool(value: Optional[Union[str, bool]], name: str) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value

    normalized = value.strip().lower()
    if normalized in TRUE_VALUES:
        return True
    if normalized in FALSE_VALUES:
        return False
    abort(400, description=f"Invalid {name}: expected true/false, 1/0, yes/no, or on/off")


@app.errorhandler(400)
def handle_bad_request(error: BadRequest) -> tuple[Response, int]:
    return jsonify({"error": error.description}), 400


@app.errorhandler(404)
def handle_not_found(error: NotFound) -> tuple[Response, int]:
    return jsonify({"error": error.description}), 404


@app.route("/")
def main() -> str:
    return "Welcome to my app!"


@app.route("/health")
def health() -> Response:
    return jsonify({"status": "healthy"})


@app.route('/robots.txt')
def static_from_root() -> Response:
    return send_from_directory(app.static_folder, request.path[1:])


@app.route("/index")
@cache.cached(query_string=True)
def get_index() -> Response:
    index = request.args.get("index", get_default_index())
    if not validate_index(index):
        return jsonify({"error": "Invalid index: must be an integer within range"}), 400
    return jsonify(index)


@app.route("/id")
@cache.cached(query_string=True)
def get_id() -> Response:
    index = request.args.get("index", get_default_index())
    if not validate_index(index):
        return jsonify({"error": "Invalid index: must be an integer within range"}), 400
    id = index_to_id(index)
    return jsonify(id)


@app.route("/name")
@cache.cached(query_string=True)
def get_name() -> Response:
    index = request.args.get("index", get_default_index())
    if not validate_index(index):
        return jsonify({"error": "Invalid index: must be an integer within range"}), 400
    name = index_to_name(index)
    return jsonify(name)


@app.route("/app")
@cache.cached(query_string=True)
def get_app() -> Response:
    index = request.args.get("index", get_default_index())
    if not validate_index(index):
        return jsonify({"error": "Invalid index: must be an integer within range"}), 400
    app = index_to_app(index)
    return jsonify(app)


@app.route("/matches")
@cache.cached(query_string=True)
def get_matches() -> Response:
    index = request.args.get("index", get_default_index())
    num_matches = request.args.get("n", get_default_num_matches())
    if not validate_index(index):
        return jsonify({"error": "Invalid index: must be an integer within range"}), 400
    if not validate_num_matches(num_matches):
        return jsonify({"error": f"Invalid num_matches: must be -1 or an integer between 0 and {get_max_num_matches()}"}), 400
    matches = index_to_matches(index, num_matches)
    return jsonify(matches)


@app.route("/similar_apps")
@cache.cached(query_string=True)
def get_similar_apps() -> Response:
    index = request.args.get("index", get_default_index())
    num_matches = request.args.get("n", get_default_num_matches())
    mirror_x = parse_bool(request.args.get("mirror"), "mirror")
    flip_y = parse_bool(request.args.get("flip"), "flip")
    if not validate_index(index):
        return jsonify({"error": "Invalid index: must be an integer within range"}), 400
    if not validate_num_matches(num_matches):
        return jsonify({"error": f"Invalid num_matches: must be -1 or an integer between 0 and {get_max_num_matches()}"}), 400
    similar_apps = index_to_similar_apps(
        index, num_matches, mirror_x=mirror_x, flip_y=flip_y
    )
    return jsonify(similar_apps)


@app.route("/index_from_id")
@cache.cached(query_string=True)
def get_index_from_id() -> Response:
    id = request.args.get("id", get_default_id())
    if not validate_id(id):
        return jsonify({"error": "Invalid id: must be an integer"}), 400
    try:
        index = id_to_index(id)
    except ValueError:
        abort(404, description="App not found")
    return jsonify(index)


@app.route("/name_from_id")
@cache.cached(query_string=True)
def get_name_from_id() -> Response:
    id = request.args.get("id", get_default_id())
    if not validate_id(id):
        return jsonify({"error": "Invalid id: must be an integer"}), 400
    try:
        name = id_to_name(id)
    except ValueError:
        abort(404, description="App not found")
    return jsonify(name)


@app.route("/app_from_id")
@cache.cached(query_string=True)
def get_app_from_id() -> Response:
    id = request.args.get("id", get_default_id())
    if not validate_id(id):
        return jsonify({"error": "Invalid id: must be an integer"}), 400
    try:
        app = id_to_app(id)
    except ValueError:
        abort(404, description="App not found")
    return jsonify(app)


@app.route("/similar_apps_from_id")
@cache.cached(query_string=True)
def get_similar_apps_from_id() -> Response:
    id = request.args.get("id", get_default_id())
    num_matches = request.args.get("n", get_default_num_matches())
    if not validate_id(id):
        return jsonify({"error": "Invalid id: must be an integer"}), 400
    if not validate_num_matches(num_matches):
        return jsonify({"error": f"Invalid num_matches: must be -1 or an integer between 0 and {get_max_num_matches()}"}), 400
    mirror_x = parse_bool(request.args.get("mirror"), "mirror")
    flip_y = parse_bool(request.args.get("flip"), "flip")
    try:
        similar_apps = id_to_similar_apps(
            id, num_matches, mirror_x=mirror_x, flip_y=flip_y
        )
    except ValueError:
        abort(404, description="App not found")
    return jsonify(similar_apps)


@app.route("/index_from_name")
@cache.cached(query_string=True)
def get_index_from_name() -> Response:
    name = request.args.get("name", get_default_name())
    try:
        index = name_to_index(name)
    except ValueError:
        abort(404, description="App not found")
    return jsonify(index)


@app.route("/id_from_name")
@cache.cached(query_string=True)
def get_id_from_name() -> Response:
    name = request.args.get("name", get_default_name())
    try:
        id = name_to_id(name)
    except ValueError:
        abort(404, description="App not found")
    return jsonify(id)


@app.route("/app_from_name")
@cache.cached(query_string=True)
def get_app_from_name() -> Response:
    name = request.args.get("name", get_default_name())
    try:
        app = name_to_app(name)
    except ValueError:
        abort(404, description="App not found")
    return jsonify(app)


@app.route("/similar_apps_from_name")
@cache.cached(query_string=True)
def get_similar_apps_from_name() -> Response:
    name = request.args.get("name", get_default_name())
    num_matches = request.args.get("n", get_default_num_matches())
    if not validate_num_matches(num_matches):
        return jsonify({"error": f"Invalid num_matches: must be -1 or an integer between 0 and {get_max_num_matches()}"}), 400
    mirror_x = parse_bool(request.args.get("mirror"), "mirror")
    flip_y = parse_bool(request.args.get("flip"), "flip")
    try:
        similar_apps = name_to_similar_apps(
            name, num_matches, mirror_x=mirror_x, flip_y=flip_y
        )
    except ValueError:
        abort(404, description="App not found")
    return jsonify(similar_apps)


@app.route("/render/")
@app.route("/render/<id>/")
@app.route("/render/<id>/<num_matches>")
def render(
    id: Optional[str] = None,
    num_matches: Optional[str] = None,
    link_to_steam_store: bool = False,
    verbose: bool = True,
    mirror_x: Optional[Union[str, bool]] = None,
    flip_y: Optional[Union[str, bool]] = None,
) -> str:
    if mirror_x is None:
        mirror_x = request.args.get("mirror")
    if flip_y is None:
        flip_y = request.args.get("flip")
    mirror_x = parse_bool(mirror_x, "mirror")
    flip_y = parse_bool(flip_y, "flip")

    if id is None:
        id = get_random_id()
    elif not validate_id(id):
        return jsonify({"error": "Invalid id: must be an integer"}), 400

    if num_matches is None:
        num_matches = get_default_num_matches_to_display()
    elif not validate_num_matches(num_matches):
        return jsonify({"error": f"Invalid num_matches: must be -1 or an integer between 0 and {get_max_num_matches()}"}), 400

    try:
        query_app, similar_apps = prepare_data_for_rendering(
            id,
            num_matches=num_matches,
            link_to_steam_store=link_to_steam_store,
            mirror_x=mirror_x,
            flip_y=flip_y,
        )
    except ValueError:
        abort(404, description="App not found")

    return render_template(
        "output.html",
        query=query_app,
        similar_apps=similar_apps,
        width=get_default_width(),
        height=get_default_height(),
        verbose=verbose,
    )


@app.route("/render_x/")
@app.route("/render_x/<id>/")
@app.route("/render_x/<id>/<num_matches>")
def render_x(id: Optional[str] = None, num_matches: Optional[str] = None, link_to_steam_store: bool = False, verbose: bool = True) -> Union[str, tuple]:
    return render(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=True,
        flip_y=False,
    )


@app.route("/render_y/")
@app.route("/render_y/<id>/")
@app.route("/render_y/<id>/<num_matches>")
def render_y(id: Optional[str] = None, num_matches: Optional[str] = None, link_to_steam_store: bool = False, verbose: bool = True) -> Union[str, tuple]:
    return render(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=False,
        flip_y=True,
    )


@app.route("/render_xy/")
@app.route("/render_xy/<id>/")
@app.route("/render_xy/<id>/<num_matches>")
def render_xy(id: Optional[str] = None, num_matches: Optional[str] = None, link_to_steam_store: bool = False, verbose: bool = True) -> Union[str, tuple]:
    return render(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=True,
        flip_y=True,
    )


@app.route("/store/")
@app.route("/store/<id>/")
@app.route("/store/<id>/<num_matches>")
def store(
    id: Optional[str] = None,
    num_matches: Optional[str] = None,
    link_to_steam_store: bool = True,
    verbose: bool = True,
    mirror_x: Optional[Union[str, bool]] = None,
    flip_y: Optional[Union[str, bool]] = None,
) -> Union[str, tuple]:
    return render(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=mirror_x,
        flip_y=flip_y,
    )


@app.route("/store_x/")
@app.route("/store_x/<id>/")
@app.route("/store_x/<id>/<num_matches>")
def store_x(id: Optional[str] = None, num_matches: Optional[str] = None, link_to_steam_store: bool = True, verbose: bool = True) -> Union[str, tuple]:
    return store(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=True,
        flip_y=False,
    )


@app.route("/store_y/")
@app.route("/store_y/<id>/")
@app.route("/store_y/<id>/<num_matches>")
def store_y(id: Optional[str] = None, num_matches: Optional[str] = None, link_to_steam_store: bool = True, verbose: bool = True) -> Union[str, tuple]:
    return store(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=False,
        flip_y=True,
    )


@app.route("/store_xy/")
@app.route("/store_xy/<id>/")
@app.route("/store_xy/<id>/<num_matches>")
def store_xy(id: Optional[str] = None, num_matches: Optional[str] = None, link_to_steam_store: bool = True, verbose: bool = True) -> Union[str, tuple]:
    return store(
        id=id,
        num_matches=num_matches,
        link_to_steam_store=link_to_steam_store,
        verbose=verbose,
        mirror_x=True,
        flip_y=True,
    )
