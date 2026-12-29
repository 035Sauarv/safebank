import os
from pathlib import Path

os.environ["AUTH_DB"] = "auth_test"

import pytest
import redis
from fastapi.testclient import TestClient

from app import passkeys, service
from app.database import get_connection
from app.main import app
from app.queries import insert_user

MIGRATIONS = Path(__file__).parent.parent / "migrations"
PASSWORD = "only-for-tests-123"


@pytest.fixture
def client(monkeypatch):
    test_redis = redis.Redis(
        host=os.getenv("REDIS_HOST", "127.0.0.1"), db=14, decode_responses=True
    )
    test_redis.flushdb()
    monkeypatch.setattr(service, "redis_client", test_redis)
    monkeypatch.setattr(passkeys, "redis_client", test_redis)

    with get_connection() as conn:
        name = conn.execute("SELECT current_database() AS name").fetchone()["name"]
        assert name == "auth_test", "Refusing to wipe a real database"
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        for file in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(file.read_text(encoding="utf-8"))
        insert_user(conn, "ravi@example.com", service.hasher.hash(PASSWORD), 1)
    return TestClient(app)
