import hmac
import os

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

key_header = APIKeyHeader(name="X-Service-Key", auto_error=False)


def require_service_key(key: str | None = Security(key_header)):
    expected = os.getenv("LEDGER_KEY", "")
    if not expected or not hmac.compare_digest((key or "").encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Service key required")
