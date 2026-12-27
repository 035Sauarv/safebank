from fastapi import APIRouter, HTTPException

from app.database import get_connection
from app.queries import find_account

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
