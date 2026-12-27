import sys
from getpass import getpass

from app.database import get_connection
from app.queries import insert_user
from app.service import hasher

email = sys.argv[1].strip().lower()
account_id = int(sys.argv[2])
password = getpass("New password (12+ characters): ")
if len(password) < 12:
    sys.exit("Password is too short")

with get_connection() as conn:
    insert_user(conn, email, hasher.hash(password), account_id)
print(f"Created {email}")
