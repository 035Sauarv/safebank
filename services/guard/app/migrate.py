import sys
from pathlib import Path

from app.database import get_connection

MIGRATIONS = Path(__file__).parent.parent / "migrations"


def migrate(baseline=False):
    """Runs each new migration file once. If one fails, none of them are saved."""
    with get_connection() as conn:
        # Only one copy of the service may migrate at a time.
        conn.execute("SELECT pg_advisory_xact_lock(20261229)")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                name       TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
        rows = conn.execute("SELECT name FROM schema_migrations").fetchall()
        done = {row["name"] for row in rows}
        new_files = [file for file in sorted(MIGRATIONS.glob("*.sql")) if file.name not in done]

        for file in new_files:
            if not baseline:
                conn.execute(file.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (name) VALUES (%s)", (file.name,))
            print("Marked as done:" if baseline else "Applied:", file.name, flush=True)

    if not new_files:
        print("Database is up to date", flush=True)


if __name__ == "__main__":
    migrate(baseline="--baseline" in sys.argv)
