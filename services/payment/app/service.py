import httpx
from fastapi import HTTPException

from app import guard, ledger_client
from app.database import get_connection
from app.queries import approve_held, find_payment, insert_payment, update_status

FINISHED = {"COMPLETED", "BLOCKED", "CANCELLED", "FAILED", "HELD"}
NOT_AVAILABLE = "A bank service is not available, try again"


def save_status(payment_id, status):
    with get_connection() as conn:
        return update_status(conn, payment_id, status)


def create_payment(payment_id, from_account_id, to_account_id, amount):
    with get_connection() as conn:
        insert_payment(conn, payment_id, from_account_id, to_account_id, amount)
        payment = find_payment(conn, payment_id)

    details = (payment["from_account_id"], payment["to_account_id"], payment["amount"])
    if details != (from_account_id, to_account_id, amount):
        raise HTTPException(status_code=409, detail="Payment ID already used")

    try:
        return process_payment(payment)
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)


def process_payment(payment):
    payment_id = payment["id"]
    if payment["status"] in FINISHED:
        return payment

    if payment["status"] == "PENDING":
        response = ledger_client.reserve(payment)
        if response.status_code in (400, 404, 409):
            return save_status(payment_id, "FAILED")
        response.raise_for_status()

        decision = guard.check(payment)
        if decision == "HOLD":
            return save_status(payment_id, "HELD")
        if decision != "ALLOW":
            ledger_client.release(payment_id).raise_for_status()
            return save_status(payment_id, "BLOCKED")
        save_status(payment_id, "APPROVED")

    response = ledger_client.commit(payment_id)
    if response.status_code == 409:
        return save_status(payment_id, "CANCELLED")
    response.raise_for_status()
    return save_status(payment_id, "COMPLETED")


def cancel_payment(payment):
    if payment["status"] == "CANCELLED":
        return payment
    if payment["status"] != "HELD":
        raise HTTPException(
            status_code=409, detail="Only a held payment can be cancelled"
        )

    try:
        response = ledger_client.release(payment["id"])
        if response.status_code == 409:
            raise HTTPException(status_code=409, detail="Payment already completed")
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)
    return save_status(payment["id"], "CANCELLED")


def complete_held(payment):
    with get_connection() as conn:
        approved = approve_held(conn, payment["id"])
    if approved is None:
        return payment
    return process_payment(approved)
