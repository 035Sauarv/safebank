import pytest

from app.auth_client import current_user
from app.database import get_connection
from app.main import app
from app.queries import find_payment
from app.service import complete_held

RAVI = {"user_id": 1, "account_id": 1, "companies": [{"account_id": 7, "role": "maker"}]}
PRIYA = {"user_id": 2, "account_id": 6, "companies": [{"account_id": 7, "role": "checker"}]}
STRANGER = {"user_id": 3, "account_id": 9, "companies": [{"account_id": 8, "role": "maker"}]}
SIGNATURE = {"sign_id": "abc", "credential": {}}


def login(user):
    app.dependency_overrides[current_user] = lambda: user


def pay(client):
    body = {"payment_id": "pay_1", "to_account_id": 2, "amount": 5000, **SIGNATURE}
    return client.post("/payments", json=body)


def not_sent(client):
    return [item["id"] for item in client.get("/me/not-sent").json()]


@pytest.fixture
def held_company_payment(client, monkeypatch):
    monkeypatch.setattr("app.guard.check", lambda payment: "HOLD")
    login(RAVI)
    body = {"payment_id": "co_1", "from_account_id": 7, "to_account_id": 2, "amount": 9000}
    client.post("/company/payments", json=body)
    login(PRIYA)
    response = client.post("/company/payments/co_1/approve", json=SIGNATURE)
    assert response.json()["status"] == "HELD"


def test_held_payment_is_listed(client, monkeypatch):
    monkeypatch.setattr("app.guard.check", lambda payment: "HOLD")
    pay(client)
    assert not_sent(client) == ["pay_1"]

    login(STRANGER)
    assert not_sent(client) == []


def test_completed_payment_is_not_listed(client):
    pay(client)

    assert not_sent(client) == []


@pytest.mark.parametrize("member", [RAVI, PRIYA])
def test_company_member_can_cancel(client, ledger, held_company_payment, member):
    login(member)
    response = client.post("/company/payments/co_1/cancel")

    assert response.json()["status"] == "CANCELLED"
    assert ledger.calls[-1] == "release"


def test_cancelled_payment_is_never_sent(client, ledger, held_company_payment):
    client.post("/company/payments/co_1/cancel")
    with get_connection() as conn:
        payment = find_payment(conn, "co_1")

    assert complete_held(payment)["status"] == "CANCELLED"
    assert "commit" not in ledger.calls


def test_other_company_cannot_cancel(client, ledger, held_company_payment):
    login(STRANGER)

    assert client.post("/company/payments/co_1/cancel").status_code == 404
    assert "release" not in ledger.calls
