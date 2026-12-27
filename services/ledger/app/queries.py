def find_account(conn, account_id: int):
    return conn.execute(
        "SELECT id, owner_name, balance, reserved FROM accounts WHERE id = %s",
        (account_id,),
    ).fetchone()


def lock_account(conn, account_id: int):
    return conn.execute(
        "SELECT id, balance, reserved FROM accounts WHERE id = %s FOR UPDATE",
        (account_id,),
    ).fetchone()


def find_reservation(conn, payment_id: str):
    return conn.execute(
        "SELECT payment_id, account_id, amount, status FROM reservations WHERE payment_id = %s",
        (payment_id,),
    ).fetchone()


def create_reservation(conn, payment_id: str, account_id: int, amount: int):
    conn.execute(
        "UPDATE accounts SET reserved = reserved + %s WHERE id = %s",
        (amount, account_id),
    )
    return conn.execute(
        """
        INSERT INTO reservations (payment_id, account_id, amount)
        VALUES (%s, %s, %s)
        RETURNING payment_id, account_id, amount, status
        """,
        (payment_id, account_id, amount),
    ).fetchone()
