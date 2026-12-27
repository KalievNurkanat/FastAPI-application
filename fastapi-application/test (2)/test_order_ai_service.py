import os

import pytest

from conftest import API, DENIED, bearer, find

ORDERS = f"{API}/order/"
CREATE = f"{API}/order/create"
CHAT = f"{API}/ai/chat"
needs_ai = pytest.mark.skipif(os.getenv("RUN_AI") != "1", reason="задайте RUN_AI=1")


def order(product_id, count=1, **extra):
    return {"created_at": None, "product_details": [{"count": count, "product": {"id": product_id}}], **extra}


# Orders
def test_get_orders(client, auth):
    r = client.get(ORDERS, headers=auth)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_create_order_appears_in_list(client, auth, product):
    before = {o["id"] for o in client.get(ORDERS, headers=auth).json()}
    r = client.post(CREATE, json=order(product["id"], 2), headers=auth)
    assert r.status_code == 200, r.text
    after = {o["id"] for o in client.get(ORDERS, headers=auth).json()}
    assert len(after - before) == 1


@pytest.mark.parametrize("method,url", [("get", ORDERS), ("post", CREATE), ("post", CHAT)])
@pytest.mark.parametrize("headers", [{}, bearer("garbage")])
def test_protected_endpoints_require_auth(client, method, url, headers):
    body = None
    if method == "post":
        body = {"prompt": "hello"} if url == CHAT else order(1)
    assert client.request(method, url, json=body, headers=headers).status_code in DENIED


@pytest.mark.parametrize("body", [
    {},
    {"created_at": None},
    {"product_details": []},
    {"created_at": "not-a-date", "product_details": []},
    {"created_at": None, "product_details": [{"count": 1}]},
    {"created_at": None, "product_details": [{"product": {"id": 1}}]},
    {"created_at": None, "product_details": [{"count": "x", "product": {"id": 1}}]},
    {"created_at": None, "product_details": [{"count": 1, "product": {}}]},
])
def test_create_order_invalid_schema(client, auth, body):
    assert client.post(CREATE, json=body, headers=auth).status_code == 422


def test_create_order_unknown_product(client, auth):
    r = client.post(CREATE, json=order(999_999_999), headers=auth)
    assert 400 <= r.status_code < 500, r.text


@pytest.mark.xfail(reason="в схеме SetProductForOrder.count нет ограничения > 0")
@pytest.mark.parametrize("count", [0, -5])
def test_create_order_non_positive_count(client, auth, product, count):
    r = client.post(CREATE, json=order(product["id"], count), headers=auth)
    assert 400 <= r.status_code < 500


@pytest.mark.xfail(reason="пустой заказ разрешён схемой")
def test_create_order_empty(client, auth):
    r = client.post(CREATE, json={"created_at": None, "product_details": []}, headers=auth)
    assert 400 <= r.status_code < 500


def test_create_order_more_than_stock(client, auth, product):
    r = client.post(CREATE, json=order(product["id"], product["count"] + 1), headers=auth)
    assert 400 <= r.status_code < 500, r.text


# AI
@pytest.mark.parametrize("body", [{}, {"prompt": None}, {"prompt": "a"}, {"prompt": "x" * 201}, {"prompt": 5}])
def test_chat_invalid_prompt(client, auth, body):
    assert client.post(CHAT, json=body, headers=auth).status_code == 422


@pytest.mark.ai
@needs_ai
@pytest.mark.parametrize("prompt", ["hi", "x" * 200])
def test_chat_success(client, auth, prompt):
    r = client.post(CHAT, json={"prompt": prompt}, headers=auth)
    assert r.status_code == 200, r.text
    assert isinstance(r.json()["AI"], str) and r.json()["AI"].strip()


# Service
def test_stats(client):
    r = client.get("/api/service/stats")
    assert r.status_code == 200
    r.json()


# Контракт: ловит новые эндпоинты без тестов и пропавшие старые
def test_openapi_operations_unchanged(client):
    expected = {
        "/api/v1/users/": {"get"}, "/api/v1/users/create": {"post"},
        "/api/v1/category/": {"get"}, "/api/v1/category/create": {"post"},
        "/api/v1/category/update": {"put"}, "/api/v1/category/partial-update": {"patch"},
        "/api/v1/category/delete": {"delete"},
        "/api/v1/product/": {"get"}, "/api/v1/product/create": {"post"},
        "/api/v1/product/update": {"put"}, "/api/v1/product/partial-update": {"patch"},
        "/api/v1/product/delete": {"delete"},
        "/api/v1/order/": {"get"}, "/api/v1/order/create": {"post"},
        "/api/v1/ai/chat": {"post"}, "/api/v1/login": {"post"},
        "/api/v1/access-token-issue": {"post"}, "/api/v1/user/me": {"get"},
        "/api/service/stats": {"get"},
    }
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert {p: set(ops) for p, ops in r.json()["paths"].items()} == expected
