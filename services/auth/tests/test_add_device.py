from fake_device import FakeDevice
from test_auth import add_device, headers, passkey_login, password_login

from app.database import get_connection


def test_password_cannot_add_a_second_device(client):
    add_device(client, FakeDevice())
    thief = headers(password_login(client).json()["token"])

    assert client.post("/passkeys/register/start", headers=thief).status_code == 403


def test_registration_started_earlier_cannot_be_finished(client):
    thief, device = headers(password_login(client).json()["token"]), FakeDevice()
    options = client.post("/passkeys/register/start", headers=thief).json()
    with get_connection() as conn:
        conn.execute("INSERT INTO passkeys VALUES ('real-device', 1, 'key', 0)")

    body = {"credential": device.register(options)}
    response = client.post("/passkeys/register/finish", json=body, headers=thief)
    assert response.status_code == 403


def test_pin_login_can_add_a_second_device(client):
    first, second = FakeDevice(), FakeDevice()
    add_device(client, first)
    response, _ = passkey_login(client, first)
    ravi = headers(response.json()["token"])
    options = client.post("/passkeys/register/start", headers=ravi).json()

    body = {"credential": second.register(options)}
    assert client.post("/passkeys/register/finish", json=body, headers=ravi).status_code == 200
