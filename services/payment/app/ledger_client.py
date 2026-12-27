import os

import httpx

LEDGER_URL = os.getenv("LEDGER_URL", "http://127.0.0.1:8200")


def reserve(payment):
    body = {
        "payment_id": payment["id"],
        "account_id": payment["from_account_id"],
        "to_account_id": payment["to_account_id"],
        "amount": payment["amount"],
    }
    return httpx.post(f"{LEDGER_URL}/reserve", json=body, timeout=5)


def commit(payment_id):
    return httpx.post(f"{LEDGER_URL}/reservations/{payment_id}/commit", timeout=5)


def release(payment_id):
    return httpx.post(f"{LEDGER_URL}/reservations/{payment_id}/release", timeout=5)
