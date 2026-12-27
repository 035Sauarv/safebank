import httpx


def fake_ledger(status, body):
    request = httpx.Request("GET", "http://ledger")
    return lambda account_id: httpx.Response(status, json=body, request=request)


def test_shows_name_but_not_balance(client, monkeypatch):
    account = {"id": 4, "owner_name": "Kiran", "balance": 99999}
    monkeypatch.setattr("app.ledger_client.get_account", fake_ledger(200, account))

    assert client.get("/accounts/4/name").json() == {"name": "Kiran"}


def test_unknown_account(client, monkeypatch):
    monkeypatch.setattr("app.ledger_client.get_account", fake_ledger(404, {}))

    assert client.get("/accounts/999/name").status_code == 404
