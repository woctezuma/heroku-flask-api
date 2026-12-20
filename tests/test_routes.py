import pytest
from app import app
from app.default_values import get_max_num_matches
from utils.file_utils import load_app_matches


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_main_route(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Welcome to my app!" in response.data


def test_health_route(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"


def test_index_route_default(client):
    response = client.get("/index")
    assert response.status_code == 200
    assert response.get_json() == "14586"


def test_index_route_with_param(client):
    response = client.get("/index?index=0")
    assert response.status_code == 200
    assert response.get_json() == "0"


def test_index_route_invalid(client):
    response = client.get("/index?index=abc")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_id_route(client):
    response = client.get("/id?index=14586")
    assert response.status_code == 200
    assert response.get_json() == 1091500


def test_name_route(client):
    response = client.get("/name?index=14586")
    assert response.status_code == 200
    assert response.get_json() == "Cyberpunk 2077"


def test_app_route(client):
    response = client.get("/app?index=14586")
    assert response.status_code == 200
    data = response.get_json()
    assert "id" in data
    assert "name" in data
    assert "steam_store_url" in data


def test_matches_route(client):
    response = client.get("/matches?index=14586&n=5")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 5


def test_matches_route_invalid_num(client):
    response = client.get("/matches?index=14586&n=abc")
    assert response.status_code == 400


def test_similar_apps_route(client):
    response = client.get("/similar_apps?index=14586&n=3")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 3


def test_index_from_id_route(client):
    response = client.get("/index_from_id?id=1091500")
    assert response.status_code == 200
    assert response.get_json() == 14586


def test_index_from_id_invalid(client):
    response = client.get("/index_from_id?id=abc")
    assert response.status_code == 400


def test_name_from_id_route(client):
    response = client.get("/name_from_id?id=1091500")
    assert response.status_code == 200
    assert response.get_json() == "Cyberpunk 2077"


def test_app_from_id_route(client):
    response = client.get("/app_from_id?id=1091500")
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == 1091500


def test_similar_apps_from_id_route(client):
    response = client.get("/similar_apps_from_id?id=1091500&n=3")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 3


def test_index_from_name_route(client):
    response = client.get("/index_from_name?name=Cyberpunk 2077")
    assert response.status_code == 200
    assert response.get_json() == 14586


def test_id_from_name_route(client):
    response = client.get("/id_from_name?name=Cyberpunk 2077")
    assert response.status_code == 200
    assert response.get_json() == 1091500


def test_app_from_name_route(client):
    response = client.get("/app_from_name?name=Cyberpunk 2077")
    assert response.status_code == 200
    data = response.get_json()
    assert data["name"] == "Cyberpunk 2077"


def test_similar_apps_from_name_route(client):
    response = client.get("/similar_apps_from_name?name=Cyberpunk 2077&n=3")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 3


def test_render_route(client):
    response = client.get("/render/1091500/")
    assert response.status_code == 200
    assert b"Cyberpunk 2077" in response.data


def test_render_route_invalid_id(client):
    response = client.get("/render/abc/")
    assert response.status_code == 400


def test_store_route(client):
    response = client.get("/store/1091500/")
    assert response.status_code == 200


def test_apidocs_route(client):
    response = client.get("/apidocs/")
    assert response.status_code == 200


def test_boolean_query_parameters(client):
    url = "/similar_apps_from_id?id=1091500&n=3"
    baseline = client.get(url).get_json()

    for value in ("false", "0", "no", "off", ""):
        response = client.get(f"{url}&mirror={value}&flip={value}")
        assert response.status_code == 200
        assert response.get_json() == baseline

    expected = client.get(f"{url}&mirror=1&flip=0").get_json()
    for value in ("true", "1", "yes", "on"):
        response = client.get(f"{url}&mirror={value}&flip=0")
        assert response.status_code == 200
        assert response.get_json() == expected


def test_render_boolean_query_parameters(client):
    default = client.get("/render/1091500/5")
    disabled = client.get("/render/1091500/5?mirror=false&flip=0")

    assert default.status_code == 200
    assert disabled.status_code == 200
    assert disabled.data == default.data


def test_invalid_boolean_query_parameter(client):
    urls = [
        "/similar_apps?index=14586&n=3&mirror=invalid",
        "/render/1091500/5?flip=invalid",
    ]
    for url in urls:
        response = client.get(url)
        assert response.status_code == 400
        assert "error" in response.get_json()


def test_store_variants_link_to_steam_store(client):
    for endpoint in ("store_x", "store_y", "store_xy"):
        response = client.get(f"/{endpoint}/1091500/1")
        assert response.status_code == 200
        assert b'href="https://store.steampowered.com/app/' in response.data


def test_index_route_rejects_out_of_range(client):
    for index in (-1, 999999999):
        response = client.get(f"/index?index={index}")
        assert response.status_code == 400
        assert "error" in response.get_json()


def test_num_matches_route_enforces_limits(client):
    for num_matches in (-2, get_max_num_matches() + 1):
        response = client.get(f"/matches?index=14586&n={num_matches}")
        assert response.status_code == 400
        assert "error" in response.get_json()

    response = client.get("/matches?index=14586&n=0")
    assert response.status_code == 200
    assert response.get_json() == []

    response = client.get(f"/matches?index=14586&n={get_max_num_matches()}")
    assert response.status_code == 200
    assert len(response.get_json()) == get_max_num_matches()

    response = client.get("/matches?index=14586&n=-1")
    assert response.status_code == 200
    assert len(response.get_json()) == load_app_matches().shape[1]


def test_unknown_app_returns_404(client):
    urls = [
        "/index_from_id?id=999999999",
        "/name_from_id?id=999999999",
        "/app_from_id?id=999999999",
        "/similar_apps_from_id?id=999999999&n=3",
        "/index_from_name?name=__missing__",
        "/id_from_name?name=__missing__",
        "/app_from_name?name=__missing__",
        "/similar_apps_from_name?name=__missing__&n=3",
        "/render/999999999/5",
        "/store/999999999/5",
    ]
    for url in urls:
        response = client.get(url)
        assert response.status_code == 404
        assert response.get_json() == {"error": "App not found"}
