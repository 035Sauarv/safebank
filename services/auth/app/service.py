import hashlib
import json
import secrets

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import HTTPException

from app.database import get_connection, redis_client
from app.queries import find_companies, find_user

MAX_ATTEMPTS = 5
BLOCK_SECONDS = 15 * 60
SESSION_SECONDS = 15 * 60

hasher = PasswordHasher()
FAKE_HASH = hasher.hash("nobody-uses-this-password")


def session_key(token):
    return "session:" + hashlib.sha256(token.encode()).hexdigest()


def count_attempt(email):
    key = f"attempts:{email}"
    with redis_client.pipeline() as pipe:
        pipe.set(key, 0, ex=BLOCK_SECONDS, nx=True)
        pipe.incr(key)
        attempts = pipe.execute()[1]
    if attempts > MAX_ATTEMPTS:
        raise HTTPException(status_code=429, detail="Too many attempts, try later")


def login(email, password):
    email = email.strip().lower()
    count_attempt(email)

    with get_connection() as conn:
        user = find_user(conn, email)

    try:
        hasher.verify(user["password_hash"] if user else FAKE_HASH, password)
    except VerifyMismatchError:
        user = None
    if user is None:
        raise HTTPException(status_code=401, detail="Wrong email or password")

    redis_client.delete(f"attempts:{email}")
    return start_session(user)


def start_session(user, method="password"):
    token = secrets.token_urlsafe(32)
    session = {
        "user_id": user["id"],
        "email": user["email"],
        "account_id": user["account_id"],
        "method": method,
    }
    redis_client.set(session_key(token), json.dumps(session), ex=SESSION_SECONDS)
    return token


def get_session(token):
    saved = redis_client.get(session_key(token))
    if saved is None:
        raise HTTPException(status_code=401, detail="Please log in")

    session = json.loads(saved)
    with get_connection() as conn:
        session["companies"] = find_companies(conn, session["user_id"])
    return session


def logout(token):
    redis_client.delete(session_key(token))
