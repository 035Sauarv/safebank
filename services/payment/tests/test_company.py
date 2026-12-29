from app.auth_client import current_user
from app.main import app

RAVI = {"user_id": 1, "account_id": 1, "companies": [{"account_id": 7, "role": "maker"}]}
PRIYA = {"user_id": 2, "account_id": 6, "companies": [{"account_id": 7, "role": "checker"}]}
STRANGER = {"user_id": 3, "account_id": 9, "companies": [{"account_id": 8, "role": "checker"}]}


def login(user):
    app.dependency_overrides[current_user] = lambda: user


def create(client):
    body = {"payment_id": "co_1", "from_account_id": 7, "to_account_id": 2, "amount": 2000}
    return client.post("/company/payments", json=body)


def approve(client):
    return client.post("/company/payments/co_1/approve")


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
