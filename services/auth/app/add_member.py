import sys

from app.database import get_connection
from app.queries import find_user, insert_member

email, account_id, role = sys.argv[1].strip().lower(), int(sys.argv[2]), sys.argv[3]

with get_connection() as conn:
    user = find_user(conn, email)
    if user is None:
        sys.exit(f"No user with email {email}")
    insert_member(conn, user["id"], account_id, role)
print(f"{email} is now a {role} for account {account_id}")
