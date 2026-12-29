import pytest
from fastapi import HTTPException

from app.auth_client import current_user, user_token
from app.main import app

RAVI = {"user_id": 1, "account_id": 1, "companies": [{"account_id": 7, "role": "maker"}]}
PRIYA = {"user_id": 2, "account_id": 6, "companies": [{"account_id": 7, "role": "checker"}]}
STRANGER = {"user_id": 3, "account_id": 9, "companies": [{"account_id": 8, "role": "checker"}]}


@pytest.fixture(autouse=True)
def signed(monkeypatch):
    """Pretends that the PIN was correct, and remembers what was signed."""
    messages = []
    monkeypatch.setattr(
        "app.auth_client.check_signature",
        lambda token, message, sign_id, credential: messages.append(message),
    )
    return messages


def login(user):
    app.dependency_overrides[current_user] = lambda: user
    app.dependency_overrides[user_token] = lambda: "token"


def create(client):
    body = {"payment_id": "co_1", "from_account_id": 7, "to_account_id": 2, "amount": 2000}
    return client.post("/company/payments", json=body)


def approve(client):
    body = {"sign_id": "abc", "credential": {}}
    return client.post("/company/payments/co_1/approve", json=body)


def test_company_payment_waits(client, ledger):
    login(RAVI)

    assert create(client).json()["status"] == "WAITING_APPROVAL"
    assert "commit" not in ledger.calls


def test_checker_can_approve(client, ledger):
    login(RAVI)
    create(client)
    login(PRIYA)

    assert approve(client).json()["status"] == "COMPLETED"
    assert ledger.calls.count("commit") == 1


def test_signature_covers_the_payment(client, signed):
    login(RAVI)
    create(client)
    login(PRIYA)
    approve(client)

    assert signed == ["approve|co_1|7|2|2000"]


def test_wrong_pin_moves_no_money(client, ledger, monkeypatch):
    def refuse(*args):
        raise HTTPException(status_code=403, detail="Your approval could not be checked")

    monkeypatch.setattr("app.auth_client.check_signature", refuse)
    login(RAVI)
    create(client)
    login(PRIYA)

    assert approve(client).status_code == 403
    assert "commit" not in ledger.calls


def test_approval_without_a_signature_is_refused(client, ledger):
    login(RAVI)
    create(client)
    login(PRIYA)

    assert client.post("/company/payments/co_1/approve").status_code == 422
    assert "commit" not in ledger.calls


def test_maker_cannot_approve(client, ledger):
    login(RAVI)
    create(client)

    assert approve(client).status_code == 404
    assert "commit" not in ledger.calls


def test_other_company_cannot_approve(client, ledger):
    login(RAVI)
    create(client)
    login(STRANGER)

    assert approve(client).status_code == 404
    assert "commit" not in ledger.calls


def test_approving_twice_pays_once(client, ledger):
    login(RAVI)
    create(client)
    login(PRIYA)
    approve(client)

    assert approve(client).status_code == 409
    assert ledger.calls.count("commit") == 1


def test_reject_gives_money_back(client, ledger):
    login(RAVI)
    create(client)
    login(PRIYA)

    response = client.post("/company/payments/co_1/reject")

    assert response.json()["status"] == "REJECTED"
    assert ledger.calls == ["reserve", "release"]


def test_checker_cannot_create(client):
    login(PRIYA)

    assert create(client).status_code == 403
