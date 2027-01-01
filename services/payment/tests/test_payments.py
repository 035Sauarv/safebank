from app.auth_client import current_user
from app.database import get_connection
from app.main import app
from app.queries import find_payment
from app.service import complete_held


def pay(client):
    body = {"payment_id": "pay_1", "to_account_id": 2, "amount": 5000, "sign_id": "abc", "credential": {}}
    return client.post("/payments", json=body)


def hold(client, monkeypatch):
    monkeypatch.setattr("app.guard.check", lambda payment: "HOLD")
    assert pay(client).json()["status"] == "HELD"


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


def test_held_payment_waits(client, ledger, monkeypatch):
    hold(client, monkeypatch)

    assert ledger.calls == ["reserve"]


def test_cancel_gives_money_back(client, ledger, monkeypatch):
    hold(client, monkeypatch)

    response = client.post("/payments/pay_1/cancel")

    assert response.json()["status"] == "CANCELLED"
    assert ledger.calls == ["reserve", "release"]


def test_receiver_cannot_cancel(client, ledger, monkeypatch):
    hold(client, monkeypatch)
    app.dependency_overrides[current_user] = lambda: {"account_id": 2}

    assert client.post("/payments/pay_1/cancel").status_code == 404


def test_held_payment_completes_later(client, ledger, monkeypatch):
    hold(client, monkeypatch)
    with get_connection() as conn:
        payment = find_payment(conn, "pay_1")

    assert complete_held(payment)["status"] == "COMPLETED"


def test_payment_continues_after_ledger_returns(client, ledger):
    ledger.down = True
    assert pay(client).json()["status"] == "PENDING"

    ledger.down = False
    assert pay(client).json()["status"] == "COMPLETED"


def test_payment_needs_login(client):
    app.dependency_overrides.clear()

    assert pay(client).status_code in (401, 403)


def test_stranger_cannot_see_payment(client):
    pay(client)
    app.dependency_overrides[current_user] = lambda: {"account_id": 3}

    assert client.get("/payments/pay_1").status_code == 404
