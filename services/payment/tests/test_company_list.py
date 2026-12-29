from app.auth_client import current_user
from app.main import app

RAVI = {"user_id": 1, "account_id": 1, "companies": [{"account_id": 7, "role": "maker"}]}
STRANGER = {"user_id": 3, "account_id": 9, "companies": [{"account_id": 8, "role": "maker"}]}


def login(user):
    app.dependency_overrides[current_user] = lambda: user


def create(client):
    login(RAVI)
    body = {"payment_id": "co_1", "from_account_id": 7, "to_account_id": 2, "amount": 2000}
    client.post("/company/payments", json=body)


def test_member_sees_company_payments(client):
    create(client)

    assert [item["id"] for item in client.get("/company/payments").json()] == ["co_1"]


def test_other_company_sees_nothing(client):
    create(client)
    login(STRANGER)

    assert client.get("/company/payments").json() == []
