import hashlib
import json
import secrets

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from webauthn import (
    generate_authentication_options,
    options_to_json,
    verify_authentication_response,
)
from webauthn.helpers import base64url_to_bytes
from webauthn.helpers.exceptions import WebAuthnException
from webauthn.helpers.structs import PublicKeyCredentialDescriptor, UserVerificationRequirement

from app import passkeys
from app.database import get_connection
from app.passkeys import CHALLENGE_SECONDS, RP_ID, WEB_ORIGIN, current_session

router = APIRouter(prefix="/passkeys/sign")


class SignStart(BaseModel):
    message: str = Field(max_length=300)


class SignFinish(BaseModel):
    sign_id: str = Field(max_length=64)
    message: str = Field(max_length=300)
    credential: dict


@router.post("/start")
def sign_start(request: SignStart, session=Depends(current_session)):
    with get_connection() as conn:
        devices = conn.execute(
            "SELECT credential_id FROM passkeys WHERE user_id = %s", (session["user_id"],)
        ).fetchall()
    if not devices:
        raise HTTPException(status_code=409, detail="Add this device on the Security page first")

    # The challenge is made from the payment, so the signature belongs only to it.
    random_part = secrets.token_hex(32)
    challenge = hashlib.sha256(f"{request.message}|{random_part}".encode()).digest()
    options = generate_authentication_options(
        rp_id=RP_ID,
        challenge=challenge,
        allow_credentials=[
            PublicKeyCredentialDescriptor(id=base64url_to_bytes(row["credential_id"]))
            for row in devices
        ],
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    sign_id = secrets.token_urlsafe(32)
    waiting = {"user_id": session["user_id"], "message": request.message, "random": random_part}
    passkeys.redis_client.set(f"passkey:sign:{sign_id}", json.dumps(waiting), ex=CHALLENGE_SECONDS)
    return {"sign_id": sign_id, "options": json.loads(options_to_json(options))}


@router.post("/finish")
def sign_finish(request: SignFinish, session=Depends(current_session)):
    saved = passkeys.redis_client.getdel(f"passkey:sign:{request.sign_id}")
    if saved is None:
        raise HTTPException(status_code=400, detail="This took too long, try again")

    refused = HTTPException(status_code=403, detail="Your approval could not be checked")
    waiting = json.loads(saved)
    if waiting["user_id"] != session["user_id"] or waiting["message"] != request.message:
        raise refused

    challenge = hashlib.sha256(f"{request.message}|{waiting['random']}".encode()).digest()
    with get_connection() as conn:
        device = conn.execute(
            """
            SELECT * FROM passkeys WHERE credential_id = %s AND user_id = %s FOR UPDATE
            """,
            (str(request.credential.get("id", "")), session["user_id"]),
        ).fetchone()
        if device is None:
            raise refused
        try:
            result = verify_authentication_response(
                credential=request.credential,
                expected_challenge=challenge,
                expected_rp_id=RP_ID,
                expected_origin=WEB_ORIGIN,
                credential_public_key=device["public_key"],
                credential_current_sign_count=device["sign_count"],
                require_user_verification=True,
            )
        except WebAuthnException:
            raise refused
        conn.execute(
            "UPDATE passkeys SET sign_count = %s WHERE credential_id = %s",
            (result.new_sign_count, device["credential_id"]),
        )
    return {"status": "signed"}
