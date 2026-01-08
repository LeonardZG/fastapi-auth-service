def test_register_success(client):
    payload = {"email": "test@example.com", "password": "Secret1234"}
    r = client.post("/auth/register", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    assert data["is_active"] is True
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    payload = {"email": "dup@example.com", "password": "Secret1234"}
    r1 = client.post("/auth/register", json=payload)
    assert r1.status_code == 201

    r2 = client.post("/auth/register", json=payload)
    assert r2.status_code == 400
    assert r2.json()["detail"] == "Email already registered"


def test_login_success_returns_token(client):
    # erst registrieren
    client.post("/auth/register", json={"email": "login@example.com", "password": "Secret1234"})

    # login ist form-data (OAuth2)
    r = client.post(
        "/auth/login",
        data={"username": "login@example.com", "password": "Secret1234"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={"email": "wrongpw@example.com", "password": "Secret1234"})

    r = client.post(
        "/auth/login",
        data={"username": "wrongpw@example.com", "password": "WRONG"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 401
    assert r.json()["detail"] == "Invalid credentials"

def get_token(client, email: str, password: str) -> str:
    client.post("/auth/register", json={"email": email, "password": password})

    r = client.post(
        "/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    return r.json()["access_token"]


def test_users_me_requires_auth(client):
    r = client.get("/users/me")
    assert r.status_code in (401, 403) 


def test_users_me_with_token(client):
    token = get_token(client, "me@example.com", "Secret1234")

    r = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert data["email"] == "me@example.com"
    assert data["is_active"] is True
