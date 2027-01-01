import time

from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST, Histogram, generate_latest

REQUESTS = Histogram(
    "http_request_seconds",
    "How long each request takes",
    ["method", "path", "status"],
)
IGNORED = {"/health", "/metrics"}


def add_metrics(app):
    @app.middleware("http")
    async def measure(request, call_next):
        start = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            route = request.scope.get("route")
            # The pattern, like /payments/{payment_id}, and never the real ID.
            path = getattr(route, "path", "unknown")
            if path not in IGNORED:
                REQUESTS.labels(request.method, path, status).observe(
                    time.perf_counter() - start
                )

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
