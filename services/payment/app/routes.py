from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, model_validator

from app.database import get_connection
from app.queries import find_payment
from app.service import create_payment

router = APIRouter()


class PaymentRequest(BaseModel):
    payment_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    from_account_id: int
    to_account_id: int
    amount: int = Field(gt=0)

    @model_validator(mode="after")
    def different_accounts(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("Cannot pay yourself")
        return self


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/payments")
def create(request: PaymentRequest):
    return create_payment(
        request.payment_id,
        request.from_account_id,
        request.to_account_id,
        request.amount,
    )


@router.get("/payments/{payment_id}")
def get_payment(payment_id: str):
    with get_connection() as conn:
        payment = find_payment(conn, payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment
