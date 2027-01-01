from prometheus_client import REGISTRY
from prometheus_client.core import GaugeMetricFamily

from app.database import get_connection
from app.queries import count_by_status, count_stuck


class PaymentCollector:
    """Counts the payments in the database each time Prometheus asks."""

    def describe(self):
        return []

    def collect(self):
        with get_connection() as conn:
            by_status = count_by_status(conn)
            stuck = count_stuck(conn)

        payments = GaugeMetricFamily(
            "safebank_payments", "Number of payments", labels=["status"]
        )
        for row in by_status:
            payments.add_metric([row["status"]], row["total"])
        yield payments
        yield GaugeMetricFamily(
            "safebank_stuck_payments", "Unfinished for more than 1 minute", value=stuck
        )


def add_payment_metrics():
    REGISTRY.register(PaymentCollector())
