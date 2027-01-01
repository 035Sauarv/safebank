import os
from pathlib import Path

os.environ["PAYMENT_DB"] = "payment_test"

import httpx
import pytest
from fastapi.testclient import TestClient

from app.auth_client import current_user, user_token
from app.database import get_connection
from app.main import app

MIGRATIONS = Path(__file__).parent.parent / "migrations"


class FakeLedger:
    def __init__(self):
        self.calls = []
        self.down = False
        self.reserve_status = 200

    def _reply(self, name, status=200):
        if self.down:
            raise httpx.ConnectError("Ledger is down")
        self.calls.append(name)
        return httpx.Response(status, request=httpx.Request("POST", "http://ledger"))

    def reserve(self, payment):
        return self._reply("reserve", self.reserve_status)

    def commit(self, payment_id):
        return self._reply("commit")

    def release(self, payment_id):
        return self._reply("release")


@pytest.fixture(autouse=True)
def signed(monkeypatch):
    """Pretends that the PIN was correct, and remembers what was signed."""
    messages = []
    monkeypatch.setattr(
        "app.auth_client.check_signature",
        lambda token, message, sign_id, credential: messages.append(message),
    )
    return messages


@pytest.fixture
def ledger(monkeypatch):
    fake = FakeLedger()
    monkeypatch.setattr("app.service.ledger_client", fake)
    monkeypatch.setattr("app.guard.check", lambda payment: "ALLOW")
    return fake


@pytest.fixture
def client(ledger):
    with get_connection() as conn:
        name = conn.execute("SELECT current_database() AS name").fetchone()["name"]
        assert name == "payment_test", "Refusing to wipe a real database"
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        for file in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(file.read_text(encoding="utf-8"))
    app.dependency_overrides[current_user] = lambda: {"account_id": 1}
    app.dependency_overrides[user_token] = lambda: "token"
    yield TestClient(app)
    app.dependency_overrides.clear()
