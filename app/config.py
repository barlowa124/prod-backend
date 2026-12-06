"""Application settings, read from the environment."""

from __future__ import annotations

import os
from dataclasses import dataclass, field


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass(frozen=True)
class Settings:
    database_url: str = field(
        default_factory=lambda: _env(
            "DATABASE_URL", "sqlite:///./data/app.db"
        )
    )
    service_name: str = field(default_factory=lambda: _env("SERVICE_NAME", "prod-backend"))
    otlp_endpoint: str = field(
        default_factory=lambda: _env("OTLP_ENDPOINT", "http://localhost:4318/v1/traces")
    )
    tracing_enabled: bool = field(
        default_factory=lambda: _env("TRACING_ENABLED", "1") == "1"
    )
    rate_limit: str = field(default_factory=lambda: _env("RATE_LIMIT", "60/minute"))
    worker_poll_seconds: float = field(
        default_factory=lambda: float(_env("WORKER_POLL_SECONDS", "1.0"))
    )
    admin_token: str = field(default_factory=lambda: _env("ADMIN_TOKEN", "dev-admin-token"))


settings = Settings()
