import os

import httpx

LEDGER_URL = os.getenv("LEDGER_URL", "http://127.0.0.1:8200")


def _post(path, body=None):
    headers = {"X-Service-Key": os.getenv("LEDGER_KEY", "")}
    return httpx.post(f"{LEDGER_URL}{path}", json=body, headers=headers, timeout=5)


def reserve(payment):
    return _post(
        "/reserve",
        {
            "payment_id": payment["id"],
            "account_id": payment["from_account_id"],
            "to_account_id": payment["to_account_id"],
            "amount": payment["amount"],
        },
    )


def commit(payment_id):
    return _post(f"/reservations/{payment_id}/commit")


def release(payment_id):
    return _post(f"/reservations/{payment_id}/release")
