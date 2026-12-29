from conftest import PASSWORD
from fake_device import FakeDevice


def password_login(client, password=PASSWORD):
    body = {"email": "ravi@example.com", "password": password}
    return client.post("/login", json=body)


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def add_device(client, device):
    ravi = headers(password_login(client).json()["token"])
    options = client.post("/passkeys/register/start", headers=ravi).json()
    body = {"credential": device.register(options)}
    return client.post("/passkeys/register/finish", json=body, headers=ravi)


def passkey_login(client, device):
    start = client.post("/passkeys/login/start").json()
    body = {"login_id": start["login_id"], "credential": device.login(start["options"])}
    return client.post("/passkeys/login/finish", json=body), body


def test_password_login(client):
    token = password_login(client).json()["token"]

    assert client.get("/me", headers=headers(token)).json()["account_id"] == 1


def test_login_locks_after_five_wrong_passwords(client):
    codes = [password_login(client, "wrong").status_code for _ in range(6)]

    assert codes == [401] * 5 + [429]


def test_passkey_login(client):
    device = FakeDevice()
    assert add_device(client, device).json() == {"status": "added"}

    response, _ = passkey_login(client, device)

    me = client.get("/me", headers=headers(response.json()["token"])).json()
    assert me["email"] == "ravi@example.com"


def test_unknown_device_is_refused(client):
    add_device(client, FakeDevice())

    response, _ = passkey_login(client, FakeDevice())

    assert response.status_code == 401


def test_copied_id_without_the_key_is_refused(client):
    device, thief = FakeDevice(), FakeDevice()
    add_device(client, device)
    thief.id = device.id

    response, _ = passkey_login(client, thief)

    assert response.status_code == 401


def test_fake_website_is_refused(client):
    device = FakeDevice()
    add_device(client, device)
    device.origin = "http://safebank-login.example"

    response, _ = passkey_login(client, device)

    assert response.status_code == 401


def test_same_answer_cannot_be_used_twice(client):
    device = FakeDevice()
    add_device(client, device)
    response, body = passkey_login(client, device)
    assert response.status_code == 200

    assert client.post("/passkeys/login/finish", json=body).status_code == 400


def test_adding_a_device_needs_login(client):
    assert client.post("/passkeys/register/start").status_code in (401, 403)
