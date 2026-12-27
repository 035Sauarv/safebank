def find_user(conn, email):
    return conn.execute("SELECT * FROM users WHERE email = %s", (email,)).fetchone()


def insert_user(conn, email, password_hash, account_id):
    conn.execute(
        "INSERT INTO users (email, password_hash, account_id) VALUES (%s, %s, %s)",
        (email, password_hash, account_id),
    )
