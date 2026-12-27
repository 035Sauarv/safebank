from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth_client import current_user
from app.database import get_connection
from app.queries import find_payment
from app.service import create_payment

router = APIRouter()


class PaymentRequest(BaseModel):
    payment_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    to_account_id: int
    amount: int = Field(gt=0)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/payments")
def create(request: PaymentRequest, user=Depends(current_user)):
    if request.to_account_id == user["account_id"]:
        raise HTTPException(status_code=400, detail="Cannot pay yourself")
    return create_payment(
        request.payment_id, user["account_id"], request.to_account_id, request.amount
    )


@router.get("/payments/{payment_id}")
def get_payment(payment_id: str, user=Depends(current_user)):
    with get_connection() as conn:
        payment = find_payment(conn, payment_id)

    allowed = payment and user["account_id"] in (
        payment["from_account_id"],
        payment["to_account_id"],
    )
    if not allowed:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment
