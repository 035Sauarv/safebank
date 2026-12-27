def find_decision(conn, payment_id):
    return conn.execute(
        "SELECT * FROM decisions WHERE payment_id = %s", (payment_id,)
    ).fetchone()


def has_paid_before(conn, from_account_id, to_account_id):
    return (
        conn.execute(
            """
        SELECT 1 FROM decisions
        WHERE from_account_id = %s AND to_account_id = %s AND decision = 'ALLOW'
        LIMIT 1
        """,
            (from_account_id, to_account_id),
        ).fetchone()
        is not None
    )


def save_decision(conn, payment, decision, reason):
    conn.execute(
        """
        INSERT INTO decisions
            (payment_id, from_account_id, to_account_id, amount, decision, reason)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (payment_id) DO NOTHING
        """,
        (
            payment.payment_id,
            payment.from_account_id,
            payment.to_account_id,
            payment.amount,
            decision,
            reason,
        ),
    )
