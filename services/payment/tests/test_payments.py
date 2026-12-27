from app.auth_client import current_user
from app.main import app

def pay(client):
    body = {
        "payment_id": "pay_1",
        "to_account_id": 2,
        "amount": 5000,
    }
    return client.post("/payments", json=body)


def test_sending_twice_pays_once(client, ledger):
    assert pay(client).json()["status"] == "COMPLETED"
    assert pay(client).json()["status"] == "COMPLETED"

    assert ledger.calls == ["reserve", "commit"]


def test_no_money_means_failed(client, ledger):
    ledger.reserve_status = 409

    assert pay(client).json()["status"] == "FAILED"
    assert "commit" not in ledger.calls


def test_blocked_payment_gives_money_back(client, ledger, monkeypatch):
    monkeypatch.setattr("app.guard.check", lambda payment: "BLOCK")

    assert pay(client).json()["status"] == "BLOCKED"
    assert ledger.calls == ["reserve", "release"]


def test_payment_continues_after_ledger_returns(client, ledger):
    ledger.down = True
    assert pay(client).status_code == 503

    ledger.down = False
    assert pay(client).json()["status"] == "COMPLETED"


def test_payment_needs_login(client):
    app.dependency_overrides.clear()

    assert pay(client).status_code in (401, 403)


def test_stranger_cannot_see_payment(client):
    pay(client)
    app.dependency_overrides[current_user] = lambda: {"account_id": 3}

    assert client.get("/payments/pay_1").status_code == 404
