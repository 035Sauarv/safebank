def insert_payment(conn, payment_id, from_account_id, to_account_id, amount):
    conn.execute(
        """
        INSERT INTO payments (id, from_account_id, to_account_id, amount)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING
        """,
        (payment_id, from_account_id, to_account_id, amount),
    )


def find_payment(conn, payment_id):
    return conn.execute(
        "SELECT * FROM payments WHERE id = %s", (payment_id,)
    ).fetchone()


def update_status(conn, payment_id, status):
    return conn.execute(
        "UPDATE payments SET status = %s, updated_at = now() WHERE id = %s RETURNING *",
        (status, payment_id),
    ).fetchone()


def find_unfinished(conn):
    return conn.execute("""
        SELECT * FROM payments
        WHERE status IN ('PENDING', 'APPROVED')
          AND updated_at < now() - interval '30 seconds'
        ORDER BY created_at
        LIMIT 100
        """).fetchall()
