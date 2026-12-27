import pytest

from conftest import API, DENIED, bearer, login, make_user, uniq

USERS = f"{API}/users/"


# GET /users/
def test_get_users_lists_created(client, user):
    r = client.get(USERS)
    assert r.status_code == 200
    assert user["username"] in [u["username"] for u in r.json()]


def test_get_users_does_not_leak_passwords(client, user):
    r = client.get(USERS)
    assert r.status_code == 200
    assert all("password" not in u and "hashed_password" not in u for u in r.json())


# POST /users/create
def test_create_user(client):
    data = make_user(client)
    assert login(client, data).status_code == 200


@pytest.mark.xfail(reason="ответ по спецификации CreateUser, то есть содержит password")
def test_create_user_response_hides_password(client):
    name = uniq("user")
    r = client.post(f"{USERS}create", json={"username": name, "email": f"{name}@example.com", "password": "secret123"})
    assert r.status_code == 200
    assert "password" not in r.json()


@pytest.mark.parametrize("field", ["username", "email", "password"])
def test_create_user_missing_field(client, field):
    body = {"username": uniq(), "email": "a@example.com", "password": "secret123"}
    del body[field]
    assert client.post(f"{USERS}create", json=body).status_code == 422


@pytest.mark.parametrize("patch", [
    {"email": "not-an-email"}, {"email": ""}, {"username": None},
    {"password": None}, {"is_active": "maybe"},
])
def test_create_user_invalid_value(client, patch):
    body = {"username": uniq(), "email": f"{uniq()}@example.com", "password": "secret123", **patch}
    assert client.post(f"{USERS}create", json=body).status_code == 422


def test_create_user_duplicate_username(client, user):
    body = {**user, "email": f"{uniq()}@example.com"}
    r = client.post(f"{USERS}create", json=body)
    assert 400 <= r.status_code < 500, r.text


# POST /login
def test_login_success(tokens):
    assert tokens["access_token"]
    assert tokens.get("type", "Bearer") == "Bearer"


@pytest.mark.parametrize("override", [{"password": "wrong-password"}, {"username": "no-such-user-xyz"}])
def test_login_bad_credentials(client, user, override):
    assert login(client, {**user, **override}).status_code in DENIED


def test_login_inactive_user(client):
    data = make_user(client, is_active=False)
    assert login(client, data).status_code in DENIED


@pytest.mark.parametrize("body", [{}, {"username": "x"}, {"password": "x"}])
def test_login_missing_fields(client, body):
    assert client.post(f"{API}/login", data=body).status_code == 422


def test_login_rejects_json(client, user):
    r = client.post(f"{API}/login", json={"username": user["username"], "password": user["password"]})
    assert r.status_code == 422


# POST /access-token-issue
def test_refresh_issues_working_access_token(client, tokens):
    assert tokens.get("refresh_token"), "login не вернул refresh_token"
    r = client.post(f"{API}/access-token-issue", headers=bearer(tokens["refresh_token"]))
    assert r.status_code == 200, r.text
    new = r.json()["access_token"]
    assert client.get(f"{API}/user/me", headers=bearer(new)).status_code == 200


def test_refresh_rejects_access_token(client, auth):
    assert client.post(f"{API}/access-token-issue", headers=auth).status_code in DENIED


# GET /user/me
def test_me(client, user, auth):
    r = client.get(f"{API}/user/me", headers=auth)
    assert r.status_code == 200
    assert user["username"] in r.text
    assert user["password"] not in r.text


def test_me_rejects_refresh_token(client, tokens):
    assert tokens.get("refresh_token")
    r = client.get(f"{API}/user/me", headers=bearer(tokens["refresh_token"]))
    assert r.status_code in DENIED


@pytest.mark.parametrize("method,path", [("get", "/user/me"), ("post", "/access-token-issue")])
@pytest.mark.parametrize("headers", [{}, bearer("garbage"), bearer("a.b.c"), {"Authorization": "Basic abc"}])
def test_auth_endpoints_reject_bad_credentials(client, method, path, headers):
    assert client.request(method, API + path, headers=headers).status_code in DENIED
