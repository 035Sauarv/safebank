def find_account(conn, account_id: int):
    return conn.execute(
        "SELECT id, owner_name, balance, reserved FROM accounts WHERE id = %s",
        (account_id,),
    ).fetchone()


def lock_accounts(conn, account_ids: list[int]):
    return conn.execute(
        """
        SELECT id, balance, reserved FROM accounts
        WHERE id = ANY(%s) ORDER BY id FOR NO KEY UPDATE
        """,
        (account_ids,),
    ).fetchall()


def find_reservation(conn, payment_id: str):
    return conn.execute(
        "SELECT * FROM reservations WHERE payment_id = %s",
        (payment_id,),
    ).fetchone()


def lock_reservation(conn, payment_id: str):
    return conn.execute(
        "SELECT * FROM reservations WHERE payment_id = %s FOR UPDATE",
        (payment_id,),
    ).fetchone()


def create_reservation(conn, payment_id, account_id, to_account_id, amount):
    conn.execute(
        "UPDATE accounts SET reserved = reserved + %s WHERE id = %s",
        (amount, account_id),
    )
    return conn.execute(
        """
        INSERT INTO reservations (payment_id, account_id, to_account_id, amount)
        VALUES (%s, %s, %s, %s)
        RETURNING *
        """,
        (payment_id, account_id, to_account_id, amount),
    ).fetchone()


def release_reservation(conn, reservation):
    conn.execute(
        "UPDATE accounts SET reserved = reserved - %s WHERE id = %s",
        (reservation["amount"], reservation["account_id"]),
    )
    return set_status(conn, reservation["payment_id"], "RELEASED")


def commit_reservation(conn, reservation):
    payment_id = reservation["payment_id"]
    sender = reservation["account_id"]
    receiver = reservation["to_account_id"]
    amount = reservation["amount"]

    conn.execute(
        "UPDATE accounts SET balance = balance - %s, reserved = reserved - %s WHERE id = %s",
        (amount, amount, sender),
    )
    conn.execute(
        "UPDATE accounts SET balance = balance + %s WHERE id = %s",
        (amount, receiver),
    )
    conn.execute(
        """
        INSERT INTO ledger_entries (account_id, payment_id, amount)
        VALUES (%s, %s, %s), (%s, %s, %s)
        """,
        (sender, payment_id, -amount, receiver, payment_id, amount),
    )
    return set_status(conn, payment_id, "COMMITTED")


def set_status(conn, payment_id: str, status: str):
    return conn.execute(
        "UPDATE reservations SET status = %s WHERE payment_id = %s RETURNING *",
        (status, payment_id),
    ).fetchone()
