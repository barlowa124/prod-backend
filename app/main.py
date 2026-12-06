"""FastAPI application factory and wiring."""

from __future__ import annotations

import hashlib
import threading

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .db import Base, engine, SessionLocal
from .metrics import REQUESTS, REQUEST_DURATION, collect_default_metrics
from .models import ApiKey
from .routers import jobs
from .tracing import setup_tracing


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def create_app() -> FastAPI:
    app = FastAPI(title=settings.service_name, version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    try:
        from slowapi import Limiter
        from slowapi.middleware import SlowAPIMiddleware
        from slowapi.util import get_remote_address

        limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])
        app.state.limiter = limiter
        app.add_middleware(SlowAPIMiddleware)
    except Exception:  # slowapi optional in minimal installs
        pass

    app.include_router(jobs.router)

    @app.post("/api/key")
    def create_api_key(payload: dict):
        label = payload.get("label", "key")
        key = payload.get("key")
        if not key:
            return {"error": "key required"}, 400
        key_hash = hash_key(key)
        db = SessionLocal()
        try:
            existing = db.query(ApiKey).filter(ApiKey.key_hash == key_hash).first()
            if existing:
                return {"id": existing.id, "label": existing.label, "key": key}
            api_key = ApiKey(label=label, key_hash=key_hash, revoked=False)
            db.add(api_key)
            db.commit()
            db.refresh(api_key)
            return {"id": api_key.id, "label": api_key.label, "key": key}
        finally:
            db.close()

    @app.get("/")
    def root():
        return {"service": settings.service_name, "status": "ok"}

    @app.get("/health")
    def health():
        return {"status": "ok", "version": "1.0.0"}

    @app.get("/metrics")
    def metrics():
        from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    @app.on_event("startup")
    def startup() -> None:
        Base.metadata.create_all(bind=engine)
        setup_tracing(app)
        threading.Thread(target=collect_default_metrics, daemon=True).start()
        from .worker import start_worker

        start_worker()

    return app


app = create_app()
