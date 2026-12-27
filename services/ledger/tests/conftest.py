import os
from pathlib import Path

os.environ["POSTGRES_DB"] = "safebank_test"
os.environ["LEDGER_KEY"] = "test-key"

import pytest
from fastapi.testclient import TestClient

from app.database import get_connection
from app.main import app

MIGRATIONS = Path(__file__).parent.parent / "migrations"


@pytest.fixture
def client():
    with get_connection() as conn:
        name = conn.execute("SELECT current_database() AS name").fetchone()["name"]
        assert name == "safebank_test", "Refusing to wipe a real database"

        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        for file in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(file.read_text(encoding="utf-8"))
        conn.execute(
            "INSERT INTO accounts (owner_name, balance) VALUES ('Ravi', 50000), ('Aman', 0)"
        )
    return TestClient(app, headers={"X-Service-Key": "test-key"})
