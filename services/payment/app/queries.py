def insert_payment(conn, payment_id, from_account_id, to_account_id, amount, created_by=None):
    conn.execute(
        """
        INSERT INTO payments
            (id, from_account_id, to_account_id, amount, needs_approval, created_by)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING
        """,
        (payment_id, from_account_id, to_account_id, amount, created_by is not None, created_by),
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


def mark_waiting(conn, payment_id):
    conn.execute(
        """
        UPDATE payments SET status = 'WAITING_APPROVAL', updated_at = now()
        WHERE id = %s AND status = 'PENDING' AND approved_by IS NULL
        """,
        (payment_id,),
    )
    return find_payment(conn, payment_id)


def save_approval(conn, payment_id, user_id):
    return conn.execute(
        """
        UPDATE payments SET approved_by = %s, status = 'PENDING', updated_at = now()
        WHERE id = %s AND status = 'WAITING_APPROVAL' AND created_by <> %s
        RETURNING *
        """,
        (user_id, payment_id, user_id),
    ).fetchone()


def find_waiting(conn, account_ids):
    return conn.execute(
        """
        SELECT * FROM payments
        WHERE status = 'WAITING_APPROVAL' AND from_account_id = ANY(%s)
        ORDER BY created_at
        LIMIT 100
        """,
        (account_ids,),
    ).fetchall()


def find_not_sent(conn, account_id):
    return conn.execute(
        """
        SELECT * FROM payments
        WHERE from_account_id = %s AND NOT needs_approval
          AND status IN ('PENDING', 'HELD', 'APPROVED')
        ORDER BY created_at DESC
        LIMIT 50
        """,
        (account_id,),
    ).fetchall()


def approve_held(conn, payment_id):
    return conn.execute(
        """
        UPDATE payments SET status = 'APPROVED', updated_at = now()
        WHERE id = %s AND status = 'HELD'
        RETURNING *
        """,
        (payment_id,),
    ).fetchone()


def find_unfinished(conn):
    return conn.execute(
        """
        SELECT * FROM payments
        WHERE status IN ('PENDING', 'APPROVED')
          AND updated_at < now() - interval '30 seconds'
        ORDER BY created_at
        LIMIT 100
        """
    ).fetchall()


def find_expired_holds(conn, minutes):
    return conn.execute(
        """
        SELECT * FROM payments
        WHERE status = 'HELD' AND updated_at < now() - make_interval(mins => %s)
        ORDER BY created_at
        LIMIT 100
        """,
        (minutes,),
    ).fetchall()


def count_by_status(conn):
    return conn.execute(
        "SELECT status, count(*) AS total FROM payments GROUP BY status"
    ).fetchall()


def count_stuck(conn):
    return conn.execute(
        """
        SELECT count(*) AS total FROM payments
        WHERE status IN ('PENDING', 'APPROVED')
          AND updated_at < now() - interval '1 minute'
        """
    ).fetchone()["total"]
