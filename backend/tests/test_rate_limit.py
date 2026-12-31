def test_login_is_limited(client):
    data = {"username": "nobody@example.com", "password": "wrong-password-here"}
    for _ in range(5):
        assert client.post("/api/v1/auth/login", data=data).status_code == 401
    assert client.post("/api/v1/auth/login", data=data).status_code == 429


def test_register_is_limited(client):
    for _ in range(10):
        client.post("/api/v1/auth/register", json={})
    assert client.post("/api/v1/auth/register", json={}).status_code == 429
