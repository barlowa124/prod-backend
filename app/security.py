"""API-key authentication."""

from __future__ import annotations

import hashlib

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from .db import SessionLocal
from .models import ApiKey

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def get_api_key_user(credentials: str | None = Depends(API_KEY_HEADER)) -> ApiKey:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing API key")
    db = SessionLocal()
    try:
        api_key = (
            db.query(ApiKey).filter(ApiKey.key_hash == hash_key(credentials)).one_or_none()
        )
    finally:
        db.close()
    if api_key is None or api_key.revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return api_key
