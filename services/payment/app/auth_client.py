import os

import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

AUTH_URL = os.getenv("AUTH_URL", "http://127.0.0.1:8400")
NOT_AVAILABLE = "Login service is not available"
bearer = HTTPBearer()


def user_token(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    return credentials.credentials


def _call(method, path, token, body=None):
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = httpx.request(
            method, f"{AUTH_URL}{path}", headers=headers, json=body, timeout=5
        )
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)

    if response.status_code in (400, 401, 403, 409):
        raise HTTPException(status_code=response.status_code, detail=response.json()["detail"])
    if response.status_code != 200:
        raise HTTPException(status_code=503, detail=NOT_AVAILABLE)
    return response.json()


def current_user(token=Depends(user_token)):
    return _call("GET", "/me", token)


def start_signature(token, message):
    return _call("POST", "/passkeys/sign/start", token, {"message": message})


def check_signature(token, message, sign_id, credential):
    body = {"message": message, "sign_id": sign_id, "credential": credential}
    return _call("POST", "/passkeys/sign/finish", token, body)
