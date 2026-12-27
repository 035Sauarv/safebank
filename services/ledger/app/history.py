def find_entries(conn, account_id: int, limit: int):
    return conn.execute(
        """
        SELECT mine.id, mine.payment_id, mine.amount, mine.created_at,
               accounts.owner_name AS other_person
        FROM ledger_entries AS mine
        LEFT JOIN ledger_entries AS other
               ON other.payment_id = mine.payment_id
              AND other.account_id <> mine.account_id
        LEFT JOIN accounts ON accounts.id = other.account_id
        WHERE mine.account_id = %s
        ORDER BY mine.id DESC
        LIMIT %s
        """,
        (account_id, limit),
    ).fetchall()
