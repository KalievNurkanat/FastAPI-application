"""
Два режима:
  APP_IMPORT=main:app pytest            -> TestClient (сервер не нужен)
  BASE_URL=http://localhost:8000 pytest -> по HTTP к запущенному серверу
ВНИМАНИЕ: тесты создают и удаляют данные. Только тестовая БД!
"""
import importlib
import os
import uuid

import httpx
import pytest

API = "/api/v1"
DENIED = (401, 403)  # HTTPBearer: 403 в старых FastAPI, 401 в новых
DELETE_OK = 404      # так объявлено в вашей спецификации (см. README)
IMAGE_IDS = [int(x) for x in os.getenv("IMAGE_IDS", "").split(",") if x]


def uniq(prefix="t"):
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def find(client, path, title):
    """create не возвращает id, поэтому ищем объект в списке по уникальному title."""
    r = client.get(path)
    assert r.status_code == 200, r.text
    return next((x for x in r.json() if x.get("title") == title), None)


def product_payload(category_id, **overrides):
    data = {
        "title": uniq("prod"), "price": 9.99, "count": 100,
        "description": "test product", "category_id": category_id,
    }
    data.update(overrides)
    return data


@pytest.fixture(scope="session")
def client():
    target = os.getenv("APP_IMPORT")
    if target:
        from fastapi.testclient import TestClient
        module, attr = target.split(":")
        app = getattr(importlib.import_module(module), attr)
        with TestClient(app, raise_server_exceptions=True) as c:
            yield c
    else:
        url = os.getenv("BASE_URL", "http://localhost:8000")
        with httpx.Client(base_url=url, timeout=30) as c:
            yield c


def make_user(client, **overrides):
    name = uniq("user")
    data = {"username": name, "email": f"{name}@example.com", "password": "Str0ng-Passw0rd!"}
    data.update(overrides)
    r = client.post(f"{API}/users/create", json=data)
    assert r.status_code == 200, r.text
    return data


def login(client, user):
    return client.post(f"{API}/login", data={"username": user["username"], "password": user["password"]})


@pytest.fixture(scope="session")
def user(client):
    return make_user(client)


@pytest.fixture(scope="session")
def tokens(client, user):
    r = login(client, user)
    assert r.status_code == 200, r.text
    return r.json()


@pytest.fixture(scope="session")
def auth(tokens):
    return bearer(tokens["access_token"])


@pytest.fixture
def category(client):
    title = uniq("cat")
    r = client.post(f"{API}/category/create", json={"title": title})
    assert r.status_code == 200, r.text
    item = find(client, f"{API}/category/", title)
    assert item, "созданная категория не появилась в списке"
    yield item
    client.delete(f"{API}/category/delete", params={"category_id": item["id"]})


@pytest.fixture
def product(client, category):
    data = product_payload(category["id"])
    r = client.post(f"{API}/product/create", json=data)
    assert r.status_code == 200, r.text
    item = find(client, f"{API}/product/", data["title"])
    assert item, "созданный продукт не появился в списке"
    yield item
    client.delete(f"{API}/product/delete", params={"product_id": item["id"]})
