from fastapi import APIRouter, Depends

from app import ledger_client
from app.auth_client import current_user
from app.database import get_connection
from app.routes import read_ledger

router = APIRouter(prefix="/company")


@router.get("/accounts")
def company_accounts(user=Depends(current_user)):
    return [
        {**read_ledger(ledger_client.get_account, item["account_id"]), "role": item["role"]}
        for item in user.get("companies", [])
    ]


@router.get("/payments")
def company_payments(user=Depends(current_user)):
    account_ids = [item["account_id"] for item in user.get("companies", [])]
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT * FROM payments
            WHERE needs_approval AND from_account_id = ANY(%s)
            ORDER BY created_at DESC
            LIMIT 50
            """,
            (account_ids,),
        ).fetchall()
