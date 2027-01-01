import httpx

from app.database import get_connection


def read_metrics(client):
    return client.get("/metrics").text


def pay(client):
    body = {"payment_id": "pay_1", "to_account_id": 2, "amount": 1000, "sign_id": "abc", "credential": {}}
    return client.post("/payments", json=body)


def test_completed_payment_is_counted(client):
    pay(client)

    assert 'safebank_payments{status="COMPLETED"} 1.0' in read_metrics(client)


def test_stuck_payment_is_visible(client, monkeypatch):
    def guard_down(payment):
        raise httpx.ConnectError("Guard is down")

    monkeypatch.setattr("app.guard.check", guard_down)
    pay(client)
    assert "safebank_stuck_payments 0.0" in read_metrics(client)

    with get_connection() as conn:
        conn.execute("UPDATE payments SET updated_at = now() - interval '2 minutes'")
    assert "safebank_stuck_payments 1.0" in read_metrics(client)


def test_metrics_do_not_contain_payment_ids(client):
    pay(client)
    client.get("/payments/pay_1")

    text = read_metrics(client)
    assert 'path="/payments/{payment_id}"' in text
    assert "pay_1" not in text
