from fake_device import FakeDevice
from test_auth import add_device, headers, password_login

PAYMENT = "approve|co_1|7|2|2500"


def start(client, device, message=PAYMENT):
    ravi = headers(password_login(client).json()["token"])
    started = client.post("/passkeys/sign/start", json={"message": message}, headers=ravi).json()
    body = {
        "sign_id": started["sign_id"],
        "message": message,
        "credential": device.login(started["options"]),
    }
    return ravi, body


def finish(client, ravi, body):
    return client.post("/passkeys/sign/finish", json=body, headers=ravi)


def test_signing_a_payment(client):
    device = FakeDevice()
    add_device(client, device)

    assert finish(client, *start(client, device)).json() == {"status": "signed"}


def test_changed_amount_is_refused(client):
    device = FakeDevice()
    add_device(client, device)
    ravi, body = start(client, device)
    body["message"] = "approve|co_1|7|2|9999999"

    assert finish(client, ravi, body).status_code == 403


def test_other_device_is_refused(client):
    add_device(client, FakeDevice())

    assert finish(client, *start(client, FakeDevice())).status_code == 403


def test_signature_works_only_once(client):
    device = FakeDevice()
    add_device(client, device)
    ravi, body = start(client, device)
    finish(client, ravi, body)

    assert finish(client, ravi, body).status_code == 400


def test_signing_needs_a_device(client):
    ravi = headers(password_login(client).json()["token"])
    response = client.post("/passkeys/sign/start", json={"message": PAYMENT}, headers=ravi)

    assert response.status_code == 409
