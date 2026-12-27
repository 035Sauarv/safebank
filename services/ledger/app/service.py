from fastapi import HTTPException

from app.database import get_connection
from app.queries import (
    commit_reservation,
    create_reservation,
    find_account,
    find_reservation,
    lock_accounts,
    lock_reservation,
    release_reservation,
)


def reserve_money(payment_id: str, account_id: int, to_account_id: int, amount: int):
    if account_id == to_account_id:
        raise HTTPException(status_code=400, detail="Cannot pay yourself")

    with get_connection() as conn:
        locked = lock_accounts(conn, [account_id])
        if not locked or find_account(conn, to_account_id) is None:
            raise HTTPException(status_code=404, detail="Account not found")

        existing = find_reservation(conn, payment_id)
        if existing:
            same_payment = (
                existing["account_id"] == account_id
                and existing["to_account_id"] == to_account_id
                and existing["amount"] == amount
            )
            if not same_payment:
                raise HTTPException(status_code=409, detail="Payment ID already used")
            return existing

        sender = locked[0]
        if amount > sender["balance"] - sender["reserved"]:
            raise HTTPException(status_code=409, detail="Not enough money")

        return create_reservation(conn, payment_id, account_id, to_account_id, amount)


def release_money(payment_id: str):
    with get_connection() as conn:
        reservation = lock_reservation(conn, payment_id)
        if reservation is None:
            raise HTTPException(status_code=404, detail="Reservation not found")
        if reservation["status"] == "RELEASED":
            return reservation
        if reservation["status"] == "COMMITTED":
            raise HTTPException(status_code=409, detail="Payment already completed")

        return release_reservation(conn, reservation)


def commit_money(payment_id: str):
    with get_connection() as conn:
        reservation = lock_reservation(conn, payment_id)
        if reservation is None:
            raise HTTPException(status_code=404, detail="Reservation not found")
        if reservation["status"] == "COMMITTED":
            return reservation
        if reservation["status"] == "RELEASED":
            raise HTTPException(status_code=409, detail="Payment was cancelled")

        lock_accounts(conn, [reservation["account_id"], reservation["to_account_id"]])
        return commit_reservation(conn, reservation)
