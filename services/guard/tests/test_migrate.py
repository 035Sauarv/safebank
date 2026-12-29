from app.database import get_connection
from app.migrate import migrate


def test_each_migration_runs_only_once(guard):
    with get_connection() as conn:
        conn.execute("DROP TABLE decisions")

    migrate()
    migrate()

    assert guard.pay(3000) == "ALLOW"
