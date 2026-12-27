def find_account(conn, account_id: int):
    return conn.execute(
        "SELECT id, owner_name, balance, reserved FROM accounts WHERE id = %s",
        (account_id,),
    ).fetchone()
