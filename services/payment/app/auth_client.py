import os

import httpx
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

AUTH_URL = os.getenv("AUTH_URL", "http://127.0.0.1:8400")
bearer = HTTPBearer()


def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    headers = {"Authorization": f"Bearer {credentials.credentials}"}
    try:
        response = httpx.get(f"{AUTH_URL}/me", headers=headers, timeout=5)
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Login service is not available")

    if response.status_code == 401:
        raise HTTPException(status_code=401, detail="Please log in")
    if response.status_code != 200:
        raise HTTPException(status_code=503, detail="Login service is not available")
    return response.json()
