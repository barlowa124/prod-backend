"""Tests for the prod-backend API."""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(scope="module")
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_create_api_key(client):
    resp = client.post("/api/key", json={"label": "test", "key": "secret"})
    assert resp.status_code == 200


def test_create_job(client):
    resp = client.post("/api/key", json={"label": "test", "key": "secret"})
    key = resp.json()
    headers = {"X-API-Key": key["key"]}

    resp = client.post(
        "/api/jobs",
        json={"kind": "echo", "payload": "hello"},
        headers=headers,
    )
    assert resp.status_code == 201
    job = resp.json()
    assert job["kind"] == "echo"
    assert job["status"] == "queued"

    resp = client.get(f"/api/jobs/{job['id']}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == job["id"]


def test_job_update(client):
    resp = client.post("/api/key", json={"label": "test", "key": "secret"})
    key = resp.json()
    headers = {"X-API-Key": key["key"]}

    resp = client.post(
        "/api/jobs",
        json={"kind": "echo", "payload": "update-me"},
        headers=headers,
    )
    job_id = resp.json()["id"]

    resp = client.patch(
        f"/api/jobs/{job_id}",
        params={"status": "succeeded", "result": "done"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "succeeded"
    assert resp.json()["result"] == "done"