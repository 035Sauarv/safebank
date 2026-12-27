import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app import ledger_client
from app.auth_client import current_user
from app.database import get_connection
from app.queries import find_payment
from app.service import NOT_AVAILABLE, cancel_payment, create_payment

router = APIRouter()


class PaymentRequest(BaseModel):
    payment_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    to_account_id: int
    amount: int = Field(gt=0)


def read_ledger(action, account_id):
    try:
        response = action(account_id)
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)
    return response.json()


def load_payment(payment_id, allowed_account_id, only_sender=False):
    with get_connection() as conn:
        payment = find_payment(conn, payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")

    allowed = [payment["from_account_id"]]
    if not only_sender:
        allowed.append(payment["to_account_id"])
    if allowed_account_id not in allowed:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/me/balance")
def my_balance(user=Depends(current_user)):
    return read_ledger(ledger_client.get_account, user["account_id"])


@router.get("/me/transactions")
def my_transactions(user=Depends(current_user)):
    return read_ledger(ledger_client.get_entries, user["account_id"])


@router.post("/payments")
def create(request: PaymentRequest, user=Depends(current_user)):
    if request.to_account_id == user["account_id"]:
        raise HTTPException(status_code=400, detail="Cannot pay yourself")
    return create_payment(
        request.payment_id, user["account_id"], request.to_account_id, request.amount
    )


@router.get("/payments/{payment_id}")
def get_payment(payment_id: str, user=Depends(current_user)):
    return load_payment(payment_id, user["account_id"])


@router.post("/payments/{payment_id}/cancel")
def cancel(payment_id: str, user=Depends(current_user)):
    payment = load_payment(payment_id, user["account_id"], only_sender=True)
    return cancel_payment(payment)
