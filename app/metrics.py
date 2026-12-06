"""Prometheus metrics."""

from __future__ import annotations

from prometheus_client import Counter, Histogram, start_http_server

REQUESTS = Counter(
    "prodbackend_http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
REQUEST_DURATION = Histogram(
    "prodbackend_http_request_duration_seconds",
    "HTTP request duration",
    ["method", "path"],
)
JOBS_SUBMITTED = Counter(
    "prodbackend_jobs_submitted_total",
    "Jobs submitted",
    ["kind"],
)
JOBS_SUCCEEDED = Counter(
    "prodbackend_jobs_succeeded_total",
    "Jobs succeeded",
    ["kind"],
)
JOBS_FAILED = Counter(
    "prodbackend_jobs_failed_total",
    "Jobs failed",
    ["kind"],
)


def collect_default_metrics():
    try:
        start_http_server(8001)
    except Exception:
        pass
