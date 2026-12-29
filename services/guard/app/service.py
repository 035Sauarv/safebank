from datetime import datetime, timezone

from app.database import get_connection, redis_client
from app.queries import find_decision, is_trusted, save_decision, sent_today

MAX_PER_MINUTE = 5
DAILY_LIMIT = 100_000
NEW_RECEIVER_LIMIT = 5_000
ONE_DAY = 24 * 60 * 60


def add_to_counter(key, amount, seconds):
    with redis_client.pipeline() as pipe:
        pipe.set(key, 0, ex=seconds, nx=True)
        pipe.incrby(key, amount)
        return pipe.execute()[1]


def decide(conn, payment):
    sender, receiver = payment.from_account_id, payment.to_account_id
    if add_to_counter(f"count:{sender}", 1, 60) > MAX_PER_MINUTE:
        return "BLOCK", "Too many payments in one minute"

    today = datetime.now(timezone.utc).date()
    daily_key = f"spent:{sender}:{today}"
    if add_to_counter(daily_key, payment.amount, ONE_DAY) > DAILY_LIMIT:
        redis_client.decrby(daily_key, payment.amount)
        return "BLOCK", "Daily limit reached"

    if not is_trusted(conn, sender, receiver):
        total = sent_today(conn, sender, receiver) + payment.amount
        if total >= NEW_RECEIVER_LIMIT:
            return "HOLD", "Large total to a new receiver"

    return "ALLOW", "Looks normal"


def check(payment):
    with get_connection() as conn:
        if find_decision(conn, payment.payment_id) is None:
            decision, reason = decide(conn, payment)
            save_decision(conn, payment, decision, reason)
        return find_decision(conn, payment.payment_id)
