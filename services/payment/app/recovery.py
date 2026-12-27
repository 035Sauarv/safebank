import logging
import os
import time

from app.database import get_connection
from app.queries import find_expired_holds, find_unfinished
from app.service import complete_held, process_payment

HOLD_MINUTES = int(os.getenv("HOLD_MINUTES", "30"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)


def run_all(payments, action):
    for payment in payments:
        try:
            result = action(payment)
            logging.info("%s is now %s", payment["id"], result["status"])
        except Exception as error:
            logging.warning("%s failed, will retry: %s", payment["id"], error)


def recover_once():
    with get_connection() as conn:
        unfinished = find_unfinished(conn)
        expired = find_expired_holds(conn, HOLD_MINUTES)
    run_all(unfinished, process_payment)
    run_all(expired, complete_held)


if __name__ == "__main__":
    logging.info("Recovery worker started, holds last %s minutes", HOLD_MINUTES)
    while True:
        try:
            recover_once()
        except Exception as error:
            logging.warning("Could not check payments: %s", error)
        time.sleep(10)
