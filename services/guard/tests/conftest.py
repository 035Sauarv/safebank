import os
from pathlib import Path

os.environ["GUARD_DB"] = "guard_test"

import pytest
import redis

from app import service
from app.database import get_connection
from app.routes import CheckRequest

MIGRATIONS = Path(__file__).parent.parent / "migrations"


class Guard:
    def __init__(self):
        self.count = 0

    def pay(self, amount, to=2):
        self.count += 1
        request = CheckRequest(
            payment_id=f"pay_{self.count}", from_account_id=1, to_account_id=to, amount=amount
        )
        return service.check(request)["decision"]

    def two_days_later(self):
        with get_connection() as conn:
            conn.execute("UPDATE decisions SET created_at = created_at - interval '2 days'")


@pytest.fixture
def guard(monkeypatch):
    test_redis = redis.Redis(
        host=os.getenv("REDIS_HOST", "127.0.0.1"), db=15, decode_responses=True
    )
    test_redis.flushdb()
    monkeypatch.setattr(service, "redis_client", test_redis)

    with get_connection() as conn:
        name = conn.execute("SELECT current_database() AS name").fetchone()["name"]
        assert name == "guard_test", "Refusing to wipe a real database"
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        for file in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(file.read_text(encoding="utf-8"))
    return Guard()
