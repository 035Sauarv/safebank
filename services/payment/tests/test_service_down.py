import httpx

from app.database import get_connection
from app.queries import find_payment
from app.service import process_payment


def pay(client):
    body = {"payment_id": "pay_1", "to_account_id": 2, "amount": 1000, "sign_id": "abc", "credential": {}}
    return client.post("/payments", json=body)


def test_payment_waits_while_guard_is_down(client, ledger, monkeypatch):
    def guard_down(payment):
        raise httpx.ConnectError("Guard is down")

    monkeypatch.setattr("app.guard.check", guard_down)
    response = pay(client)
    assert response.status_code == 200
    assert response.json()["status"] == "PENDING"
    assert "commit" not in ledger.calls

    monkeypatch.setattr("app.guard.check", lambda payment: "ALLOW")
    with get_connection() as conn:
        payment = find_payment(conn, "pay_1")
    assert process_payment(payment)["status"] == "COMPLETED"
    assert ledger.calls.count("commit") == 1
