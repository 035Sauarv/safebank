from fastapi import APIRouter, HTTPException

from app.database import get_connection
from app.queries import find_account
from pydantic import BaseModel, Field
from app.service import commit_money, release_money, reserve_money

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/about")
def about():
    return {
        "service": "ledger",
        "description": "Keeps track of balances and money movements",
        "version": "0.1.0",
    }


@router.get("/accounts/{account_id}")
def get_account(account_id: int):
    with get_connection() as conn:
        account = find_account(conn, account_id)

    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    account["available"] = account["balance"] - account["reserved"]
    return account


class ReserveRequest(BaseModel):
    payment_id: str = Field(min_length=1)
    account_id: int
    to_account_id: int
    amount: int = Field(gt=0)


@router.post("/reserve")
def reserve(request: ReserveRequest):
    return reserve_money(
        request.payment_id, request.account_id, request.to_account_id, request.amount
    )


@router.post("/reservations/{payment_id}/release")
def release(payment_id: str):
    return release_money(payment_id)


@router.post("/reservations/{payment_id}/commit")
def commit(payment_id: str):
    return commit_money(payment_id)
