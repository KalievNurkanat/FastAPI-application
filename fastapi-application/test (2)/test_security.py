"""В спецификации эти операции открыты всем. xfail снимется (XPASS), когда добавите авторизацию."""
import pytest

from conftest import API, DENIED


@pytest.mark.xfail(reason="эндпоинт без авторизации")
@pytest.mark.parametrize("method,path", [
    ("get", "/users/"),
    ("post", "/category/create"),
    ("put", "/category/update?category_id=999999999"),
    ("patch", "/category/partial-update?category_id=999999999"),
    ("delete", "/category/delete?category_id=999999999"),
    ("post", "/product/create"),
    ("put", "/product/update?product_id=999999999"),
    ("patch", "/product/partial-update?product_id=999999999"),
    ("delete", "/product/delete?product_id=999999999"),
])
def test_anonymous_access_denied(client, method, path):
    assert client.request(method, API + path).status_code in DENIED
