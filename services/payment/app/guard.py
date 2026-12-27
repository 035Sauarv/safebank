import os

import httpx

GUARD_URL = os.getenv("GUARD_URL", "http://guard:8000")


def check(payment):
    body = {
        "payment_id": payment["id"],
        "from_account_id": payment["from_account_id"],
        "to_account_id": payment["to_account_id"],
        "amount": payment["amount"],
    }
    response = httpx.post(f"{GUARD_URL}/check", json=body, timeout=5)
    response.raise_for_status()
    return response.json()["decision"]
