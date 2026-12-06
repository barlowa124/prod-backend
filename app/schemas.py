"""Pydantic schemas."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field, ConfigDict


class ApiKeyCreate(BaseModel):
    label: str
    key: str


class JobCreate(BaseModel):
    kind: str = Field(min_length=1, max_length=40)
    payload: str = Field(default="", max_length=65536)


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    kind: str
    status: str
    attempts: int
    payload: str
    result: Optional[str] = ""
    created_at: Any
    updated_at: Any


class JobUpdate(BaseModel):
    status: str
    result: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
