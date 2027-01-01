from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app import auth_client
from app.auth_client import current_user, user_token
from app.database import get_connection
from app.queries import find_payment, find_waiting
from app.service import approve_payment, cancel_payment, create_payment, reject_payment

router = APIRouter(prefix="/company")


class CompanyPayment(BaseModel):
    payment_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    from_account_id: int
    to_account_id: int
    amount: int = Field(gt=0)


class Approval(BaseModel):
    sign_id: str = Field(max_length=64)
    credential: dict


def accounts_with_role(user, role):
    companies = user.get("companies", [])
    return [item["account_id"] for item in companies if item["role"] == role]


def load_for_checker(payment_id, user):
    with get_connection() as conn:
        payment = find_payment(conn, payment_id)
    if (
        payment is None
        or not payment["needs_approval"]
        or payment["from_account_id"] not in accounts_with_role(user, "checker")
    ):
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


def load_for_member(payment_id, user):
    with get_connection() as conn:
        payment = find_payment(conn, payment_id)
    members = accounts_with_role(user, "maker") + accounts_with_role(user, "checker")
    if (
        payment is None
        or not payment["needs_approval"]
        or payment["from_account_id"] not in members
    ):
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


def approval_message(payment):
    parts = (
        payment["id"],
        payment["from_account_id"],
        payment["to_account_id"],
        payment["amount"],
    )
    return "approve|" + "|".join(str(part) for part in parts)


@router.post("/payments")
def create(request: CompanyPayment, user=Depends(current_user)):
    if request.from_account_id not in accounts_with_role(user, "maker"):
        raise HTTPException(status_code=403, detail="You are not a maker for this company")
    if request.from_account_id == request.to_account_id:
        raise HTTPException(status_code=400, detail="Cannot pay the same account")
    return create_payment(
        request.payment_id,
        request.from_account_id,
        request.to_account_id,
        request.amount,
        created_by=user["user_id"],
    )


@router.get("/approvals")
def approvals(user=Depends(current_user)):
    with get_connection() as conn:
        return find_waiting(conn, accounts_with_role(user, "checker"))


@router.post("/payments/{payment_id}/approve/start")
def approve_start(payment_id: str, user=Depends(current_user), token=Depends(user_token)):
    payment = load_for_checker(payment_id, user)
    if payment["status"] != "WAITING_APPROVAL":
        raise HTTPException(status_code=409, detail="Payment is not waiting for approval")
    return auth_client.start_signature(token, approval_message(payment))


@router.post("/payments/{payment_id}/approve")
def approve(
    payment_id: str,
    request: Approval,
    user=Depends(current_user),
    token=Depends(user_token),
):
    payment = load_for_checker(payment_id, user)
    auth_client.check_signature(
        token, approval_message(payment), request.sign_id, request.credential
    )
    return approve_payment(payment, user["user_id"])


@router.post("/payments/{payment_id}/cancel")
def cancel(payment_id: str, user=Depends(current_user)):
    return cancel_payment(load_for_member(payment_id, user))


@router.post("/payments/{payment_id}/reject")
def reject(payment_id: str, user=Depends(current_user)):
    return reject_payment(load_for_checker(payment_id, user))
