import pytest
from app import app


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
