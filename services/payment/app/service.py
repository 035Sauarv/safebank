import httpx
from fastapi import HTTPException

from app import guard, ledger_client
from app.database import get_connection
from app.queries import (
    approve_held,
    find_payment,
    insert_payment,
    mark_waiting,
    save_approval,
    update_status,
)

FINISHED = {
    "WAITING_APPROVAL", "HELD", "COMPLETED", "BLOCKED", "CANCELLED", "REJECTED", "FAILED",
}
NOT_AVAILABLE = "A bank service is not available, try again"


def save_status(payment_id, status):
    with get_connection() as conn:
        return update_status(conn, payment_id, status)


def process_now(payment):
    try:
        return process_payment(payment)
    except httpx.HTTPError:
        # The payment is already saved, and the recovery worker will finish it.
        with get_connection() as conn:
            return find_payment(conn, payment["id"])


def create_payment(payment_id, from_account_id, to_account_id, amount, created_by=None):
    with get_connection() as conn:
        insert_payment(conn, payment_id, from_account_id, to_account_id, amount, created_by)
        payment = find_payment(conn, payment_id)

    saved = (
        payment["from_account_id"],
        payment["to_account_id"],
        payment["amount"],
        payment["created_by"],
    )
    if saved != (from_account_id, to_account_id, amount, created_by):
        raise HTTPException(status_code=409, detail="Payment ID already used")
    return process_now(payment)


def process_payment(payment):
    payment_id = payment["id"]
    if payment["status"] in FINISHED:
        return payment

    if payment["status"] == "PENDING":
        response = ledger_client.reserve(payment)
        if response.status_code in (400, 404, 409):
            return save_status(payment_id, "FAILED")
        response.raise_for_status()

        if payment["needs_approval"] and payment["approved_by"] is None:
            with get_connection() as conn:
                return mark_waiting(conn, payment_id)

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


def approve_payment(payment, user_id):
    with get_connection() as conn:
        approved = save_approval(conn, payment["id"], user_id)
    if approved is None:
        raise HTTPException(status_code=409, detail="Payment is not waiting for approval")
    return process_now(approved)


def reject_payment(payment):
    if payment["status"] != "WAITING_APPROVAL":
        raise HTTPException(status_code=409, detail="Payment is not waiting for approval")
    return give_money_back(payment, "REJECTED")


def cancel_payment(payment):
    if payment["status"] == "CANCELLED":
        return payment
    if payment["status"] != "HELD":
        raise HTTPException(status_code=409, detail="Only a held payment can be cancelled")
    return give_money_back(payment, "CANCELLED")


def give_money_back(payment, status):
    try:
        response = ledger_client.release(payment["id"])
        if response.status_code == 409:
            raise HTTPException(status_code=409, detail="Payment already completed")
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)
    return save_status(payment["id"], status)


def complete_held(payment):
    with get_connection() as conn:
        approved = approve_held(conn, payment["id"])
    if approved is None:
        return payment
    return process_payment(approved)
