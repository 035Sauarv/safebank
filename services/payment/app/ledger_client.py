import os

import httpx

LEDGER_URL = os.getenv("LEDGER_URL", "http://127.0.0.1:8200")


def _call(method, path, body=None):
    headers = {"X-Service-Key": os.getenv("LEDGER_KEY", "")}
    return httpx.request(
        method, f"{LEDGER_URL}{path}", json=body, headers=headers, timeout=5
    )


def get_account(account_id):
    return _call("GET", f"/accounts/{account_id}")


def get_entries(account_id):
    return _call("GET", f"/accounts/{account_id}/entries")


def reserve(payment):
    return _call(
        "POST",
        "/reserve",
        {
            "payment_id": payment["id"],
            "account_id": payment["from_account_id"],
            "to_account_id": payment["to_account_id"],
            "amount": payment["amount"],
        },
    )


def commit(payment_id):
    return _call("POST", f"/reservations/{payment_id}/commit")


def release(payment_id):
    return _call("POST", f"/reservations/{payment_id}/release")
