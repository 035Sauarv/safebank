import json
import os
import secrets

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from webauthn import (
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers import base64url_to_bytes, bytes_to_base64url
from webauthn.helpers.exceptions import WebAuthnException
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app.database import get_connection, redis_client
from app.routes import bearer
from app.service import get_session, start_session

RP_ID = os.getenv("RP_ID", "localhost")
WEB_ORIGIN = os.getenv("WEB_ORIGIN", "http://localhost:3000")
CHALLENGE_SECONDS = 120

router = APIRouter(prefix="/passkeys")


class RegisterFinish(BaseModel):
    credential: dict


class LoginFinish(BaseModel):
    login_id: str = Field(max_length=64)
    credential: dict


def current_session(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    return get_session(credentials.credentials)


def save_challenge(key, challenge):
    redis_client.set(key, bytes_to_base64url(challenge), ex=CHALLENGE_SECONDS)


def use_challenge(key):
    challenge = redis_client.getdel(key)
    if challenge is None:
        raise HTTPException(status_code=400, detail="This took too long, try again")
    return base64url_to_bytes(challenge)


def devices_before_adding(conn, session):
    """A stolen password must not be enough to add a second device."""
    conn.execute("SELECT id FROM users WHERE id = %s FOR UPDATE", (session["user_id"],))
    devices = conn.execute(
        "SELECT credential_id FROM passkeys WHERE user_id = %s", (session["user_id"],)
    ).fetchall()
    if devices and session.get("method") != "passkey":
        raise HTTPException(
            status_code=403, detail="Log in with your PIN to add another device"
        )
    return devices


@router.post("/register/start")
def register_start(session=Depends(current_session)):
    with get_connection() as conn:
        existing = devices_before_adding(conn, session)

    options = generate_registration_options(
        rp_id=RP_ID,
        rp_name="SafeBank",
        user_id=str(session["user_id"]).encode(),
        user_name=session["email"],
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.REQUIRED,
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
        exclude_credentials=[
            PublicKeyCredentialDescriptor(id=base64url_to_bytes(row["credential_id"]))
            for row in existing
        ],
    )
    save_challenge(f"passkey:register:{session['user_id']}", options.challenge)
    return json.loads(options_to_json(options))


@router.post("/register/finish")
def register_finish(request: RegisterFinish, session=Depends(current_session)):
    challenge = use_challenge(f"passkey:register:{session['user_id']}")
    try:
        passkey = verify_registration_response(
            credential=request.credential,
            expected_challenge=challenge,
            expected_rp_id=RP_ID,
            expected_origin=WEB_ORIGIN,
            require_user_verification=True,
        )
    except WebAuthnException:
        raise HTTPException(status_code=400, detail="This device could not be added")

    with get_connection() as conn:
        devices_before_adding(conn, session)
        conn.execute(
            """
            INSERT INTO passkeys (credential_id, user_id, public_key, sign_count)
            VALUES (%s, %s, %s, %s)
            """,
            (
                bytes_to_base64url(passkey.credential_id),
                session["user_id"],
                passkey.credential_public_key,
                passkey.sign_count,
            ),
        )
    return {"status": "added"}


@router.post("/login/start")
def login_start():
    options = generate_authentication_options(
        rp_id=RP_ID, user_verification=UserVerificationRequirement.REQUIRED
    )
    login_id = secrets.token_urlsafe(32)
    save_challenge(f"passkey:login:{login_id}", options.challenge)
    return {"login_id": login_id, "options": json.loads(options_to_json(options))}


@router.post("/login/finish")
def login_finish(request: LoginFinish):
    challenge = use_challenge(f"passkey:login:{request.login_id}")
    failed = HTTPException(status_code=401, detail="Login failed, try again")

    with get_connection() as conn:
        user = conn.execute(
            """
            SELECT users.id, users.email, users.account_id,
                   passkeys.credential_id, passkeys.public_key, passkeys.sign_count
            FROM passkeys JOIN users ON users.id = passkeys.user_id
            WHERE passkeys.credential_id = %s
            FOR UPDATE OF passkeys
            """,
            (str(request.credential.get("id", "")),),
        ).fetchone()
        if user is None:
            raise failed

        try:
            result = verify_authentication_response(
                credential=request.credential,
                expected_challenge=challenge,
                expected_rp_id=RP_ID,
                expected_origin=WEB_ORIGIN,
                credential_public_key=user["public_key"],
                credential_current_sign_count=user["sign_count"],
                require_user_verification=True,
            )
        except WebAuthnException:
            raise failed

        conn.execute(
            "UPDATE passkeys SET sign_count = %s WHERE credential_id = %s",
            (result.new_sign_count, user["credential_id"]),
        )
    return {"token": start_session(user, method="passkey")}
