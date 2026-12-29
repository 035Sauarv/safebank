def find_user(conn, email):
    return conn.execute("SELECT * FROM users WHERE email = %s", (email,)).fetchone()


def insert_user(conn, email, password_hash, account_id):
    conn.execute(
        "INSERT INTO users (email, password_hash, account_id) VALUES (%s, %s, %s)",
        (email, password_hash, account_id),
    )


def find_companies(conn, user_id):
    return conn.execute(
        """
        SELECT account_id, role FROM company_members
        WHERE user_id = %s ORDER BY account_id
        """,
        (user_id,),
    ).fetchall()


def insert_member(conn, user_id, account_id, role):
    conn.execute(
        "INSERT INTO company_members (user_id, account_id, role) VALUES (%s, %s, %s)",
        (user_id, account_id, role),
    )