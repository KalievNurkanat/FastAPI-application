import pytest

from conftest import API, DELETE_OK, find, product_payload, uniq

BASE = f"{API}/product"
LIST = f"{BASE}/"
FIELDS = ["title", "price", "count", "description", "category_id"]
INVALID = [
    {"title": "x" * 256}, {"title": None},
    {"price": 0}, {"price": -1}, {"price": "abc"},
    {"count": 0}, {"count": -1}, {"count": 10001}, {"count": 1.5},
    {"description": "x" * 256},
    {"category_id": "abc"},
]


def cleanup(client, title):
    item = find(client, LIST, title)
    if item:
        client.delete(f"{BASE}/delete", params={"product_id": item["id"]})


def test_get_products(client, product):
    r = client.get(LIST)
    assert r.status_code == 200
    assert product["id"] in [p["id"] for p in r.json()]


@pytest.mark.parametrize("override", [
    {}, {"price": 0.01}, {"count": 1}, {"count": 10000},
    {"description": "x" * 250}, {"title": "max"},
])
def test_create_product_boundaries(client, category, override):
    if override.get("title") == "max":
        override = {"title": (uniq() * 6)[:55]}
    data = {**product_payload(category["id"]), **override}
    r = client.post(f"{BASE}/create", json=data)
    assert r.status_code == 200, r.text
    item = find(client, LIST, data["title"])
    assert item
    assert item["count"] == data["count"]
    assert float(item["price"]) == pytest.approx(data["price"])
    cleanup(client, data["title"])


@pytest.mark.parametrize("field", FIELDS)
def test_create_product_missing_field(client, category, field):
    data = product_payload(category["id"])
    del data[field]
    assert client.post(f"{BASE}/create", json=data).status_code == 422


@pytest.mark.parametrize("override", INVALID)
def test_create_product_invalid(client, category, override):
    data = {**product_payload(category["id"]), **override}
    assert client.post(f"{BASE}/create", json=data).status_code == 422


def test_create_product_unknown_category(client):
    r = client.post(f"{BASE}/create", json=product_payload(999_999_999))
    assert 400 <= r.status_code < 500, r.text


@pytest.mark.parametrize("method,path", [("put", "update"), ("patch", "partial-update")])
class TestUpdateProduct:
    def test_full_body_persists(self, client, product, category, method, path):
        data = product_payload(category["id"], price=55.5, count=7)
        r = client.request(method, f"{BASE}/{path}", params={"product_id": product["id"]}, json=data)
        assert r.status_code == 200, r.text
        item = find(client, LIST, data["title"])
        assert item["id"] == product["id"]
        assert item["count"] == 7
        assert float(item["price"]) == pytest.approx(55.5)

    @pytest.mark.parametrize("override", INVALID)
    def test_invalid_body(self, client, product, category, method, path, override):
        data = {**product_payload(category["id"]), **override}
        r = client.request(method, f"{BASE}/{path}", params={"product_id": product["id"]}, json=data)
        assert r.status_code == 422

    @pytest.mark.parametrize("params", [{}, {"product_id": "abc"}])
    def test_invalid_id(self, client, category, method, path, params):
        r = client.request(method, f"{BASE}/{path}", params=params, json=product_payload(category["id"]))
        assert r.status_code == 422

    def test_nonexistent(self, client, category, method, path):
        r = client.request(method, f"{BASE}/{path}", params={"product_id": 999_999_999},
                           json=product_payload(category["id"]))
        assert 400 <= r.status_code < 500, r.text


@pytest.mark.xfail(reason="PATCH использует UpdateProduct, где все поля обязательны")
def test_patch_single_field(client, product):
    r = client.patch(f"{BASE}/partial-update", params={"product_id": product["id"]}, json={"price": 1.5})
    assert r.status_code == 200, r.text


def test_delete_product(client, product):
    r = client.delete(f"{BASE}/delete", params={"product_id": product["id"]})
    assert r.status_code == DELETE_OK, r.text
    assert find(client, LIST, product["title"]) is None


def test_delete_product_nonexistent(client):
    r = client.delete(f"{BASE}/delete", params={"product_id": 999_999_999})
    assert 400 <= r.status_code < 500


@pytest.mark.parametrize("params", [{}, {"product_id": "abc"}])
def test_delete_product_invalid_id(client, params):
    assert client.delete(f"{BASE}/delete", params=params).status_code == 422
