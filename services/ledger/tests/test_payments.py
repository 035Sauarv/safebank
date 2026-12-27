def reserve(client, payment_id="pay_1", amount=30000):
    body = {
        "payment_id": payment_id,
        "account_id": 1,
        "to_account_id": 2,
        "amount": amount,
    }
    return client.post("/reserve", json=body)


def test_commit_twice_moves_money_once(client):
    held = reserve(client)
    assert held.status_code == 200, held.text

    first = client.post("/reservations/pay_1/commit")
    assert first.status_code == 200, first.text

    second = client.post("/reservations/pay_1/commit")
    assert second.status_code == 200, second.text

    assert client.get("/accounts/1").json()["balance"] == 20000
    assert client.get("/accounts/2").json()["balance"] == 30000


def test_cannot_reserve_more_than_available(client):
    response = reserve(client, amount=60000)

    assert response.status_code == 409


def test_negative_amount_is_refused(client):
    response = reserve(client, amount=-500)

    assert response.status_code == 422


def test_release_gives_money_back(client):
    reserve(client)
    response = client.post("/reservations/pay_1/release")
    assert response.status_code == 200, response.text

    assert client.get("/accounts/1").json()["available"] == 50000


def test_wrong_key_is_refused(client):
    response = client.get("/accounts/1", headers={"X-Service-Key": "wrong"})

    assert response.status_code == 401
