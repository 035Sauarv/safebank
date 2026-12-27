import httpx

from app.main import app


def test_balance_uses_my_own_account(client, monkeypatch):
    def fake_account(account_id):
        request = httpx.Request("GET", "http://ledger")
        return httpx.Response(200, json={"id": account_id}, request=request)

    monkeypatch.setattr("app.ledger_client.get_account", fake_account)

    assert client.get("/me/balance?account_id=2").json()["id"] == 1


def test_balance_needs_login(client):
    app.dependency_overrides.clear()

    assert client.get("/me/balance").status_code in (401, 403)
