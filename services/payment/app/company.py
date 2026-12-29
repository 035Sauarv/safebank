from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth_client import current_user
from app.database import get_connection
from app.queries import find_payment, find_waiting
from app.service import approve_payment, create_payment, reject_payment

router = APIRouter(prefix="/company")


class CompanyPayment(BaseModel):
    payment_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    from_account_id: int
    to_account_id: int
    amount: int = Field(gt=0)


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


@router.post("/payments/{payment_id}/approve")
def approve(payment_id: str, user=Depends(current_user)):
    return approve_payment(load_for_checker(payment_id, user), user["user_id"])


@router.post("/payments/{payment_id}/reject")
def reject(payment_id: str, user=Depends(current_user)):
    return reject_payment(load_for_checker(payment_id, user))
