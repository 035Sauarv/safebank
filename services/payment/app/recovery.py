import logging
import time

from app.database import get_connection
from app.queries import find_unfinished
from app.service import process_payment

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)


def recover_once():
    with get_connection() as conn:
        payments = find_unfinished(conn)

    for payment in payments:
        try:
            result = process_payment(payment)
            logging.info("%s is now %s", payment["id"], result["status"])
        except Exception as error:
            logging.warning("%s failed, will retry: %s", payment["id"], error)


if __name__ == "__main__":
    logging.info("Recovery worker started")
    while True:
        try:
            recover_once()
        except Exception as error:
            logging.warning("Could not check payments: %s", error)
        time.sleep(10)
