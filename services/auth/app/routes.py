from fastapi import APIRouter, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app import service

router = APIRouter()
bearer = HTTPBearer()


class LoginRequest(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(max_length=128)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/login")
def login(request: LoginRequest):
    return {"token": service.login(request.email, request.password)}


@router.get("/me")
def me(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    return service.get_session(credentials.credentials)


@router.post("/logout")
def logout(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    service.logout(credentials.credentials)
    return {"status": "logged out"}
