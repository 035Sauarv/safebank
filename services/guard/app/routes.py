from fastapi import APIRouter
from pydantic import BaseModel, Field

from app import service

router = APIRouter()


class CheckRequest(BaseModel):
    payment_id: str
    from_account_id: int
    to_account_id: int
    amount: int = Field(gt=0)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/check")
def check(request: CheckRequest):
    return service.check(request)
