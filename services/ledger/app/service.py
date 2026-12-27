from fastapi import HTTPException

from app.database import get_connection
from app.queries import create_reservation, find_reservation, lock_account


def reserve_money(payment_id: str, account_id: int, amount: int):
    with get_connection() as conn:
        account = lock_account(conn, account_id)
        if account is None:
            raise HTTPException(status_code=404, detail="Account not found")

        existing = find_reservation(conn, payment_id)
        if existing:
            if existing["account_id"] != account_id or existing["amount"] != amount:
                raise HTTPException(status_code=409, detail="Payment ID already used")
            return existing

        available = account["balance"] - account["reserved"]
        if amount > available:
            raise HTTPException(status_code=409, detail="Not enough money")

        return create_reservation(conn, payment_id, account_id, amount)
