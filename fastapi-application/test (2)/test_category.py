import pytest

from conftest import API, DELETE_OK, find, uniq

BASE = f"{API}/category"
LIST = f"{BASE}/"


def test_get_categories(client, category):
    r = client.get(LIST)
    assert r.status_code == 200
    assert category in r.json()


@pytest.mark.parametrize("length", [1, 55])
def test_create_category_valid_lengths(client, length):
    title = uniq() * 6
    title = title[:length] if length > 1 else "Q"
    r = client.post(f"{BASE}/create", json={"title": title})
    # "Q" не уникален: при повторном запуске возможен отказ
    assert r.status_code in ((200,) if length > 1 else (200, 400, 409)), r.text
    item = find(client, LIST, title)
    assert item
    client.delete(f"{BASE}/delete", params={"category_id": item["id"]})


@pytest.mark.parametrize("body", [{}, {"title": None}, {"title": 123}, {"title": "x" * 56}])
def test_create_category_invalid(client, body):
    assert client.post(f"{BASE}/create", json=body).status_code == 422


@pytest.mark.parametrize("method,path", [("put", "update"), ("patch", "partial-update")])
class TestUpdateCategory:
    def test_success_persists(self, client, category, method, path):
        title = uniq("new")
        r = client.request(method, f"{BASE}/{path}", params={"category_id": category["id"]}, json={"title": title})
        assert r.status_code == 200, r.text
        assert r.json()["title"] == title
        assert find(client, LIST, title)["id"] == category["id"]

    @pytest.mark.parametrize("body", [{}, {"title": None}, {"title": "x" * 56}])
    def test_invalid_body(self, client, category, method, path, body):
        if method == "patch" and body == {}:
            pytest.skip("пустой PATCH может быть допустимым")
        r = client.request(method, f"{BASE}/{path}", params={"category_id": category["id"]}, json=body)
        assert r.status_code == 422

    @pytest.mark.parametrize("params", [{}, {"category_id": "abc"}])
    def test_invalid_id(self, client, method, path, params):
        r = client.request(method, f"{BASE}/{path}", params=params, json={"title": "x"})
        assert r.status_code == 422

    def test_nonexistent(self, client, method, path):
        r = client.request(method, f"{BASE}/{path}", params={"category_id": 999_999_999}, json={"title": uniq()})
        assert 400 <= r.status_code < 500, r.text


def test_delete_category(client, category):
    r = client.delete(f"{BASE}/delete", params={"category_id": category["id"]})
    assert r.status_code == DELETE_OK, r.text
    assert find(client, LIST, category["title"]) is None


def test_delete_category_nonexistent(client):
    r = client.delete(f"{BASE}/delete", params={"category_id": 999_999_999})
    assert 400 <= r.status_code < 500


@pytest.mark.parametrize("params", [{}, {"category_id": "abc"}])
def test_delete_category_invalid_id(client, params):
    assert client.delete(f"{BASE}/delete", params=params).status_code == 422
