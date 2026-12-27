import httpx
from fastapi import APIRouter, Depends, HTTPException

from app import ledger_client
from app.auth_client import current_user
from app.service import NOT_AVAILABLE

router = APIRouter()


@router.get("/accounts/{account_id}/name")
def account_name(account_id: int, user=Depends(current_user)):
    try:
        response = ledger_client.get_account(account_id)
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="No account with this number")
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)
    return {"name": response.json()["owner_name"]}
