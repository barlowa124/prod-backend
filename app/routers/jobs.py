"""Jobs router."""

from __future__ import annotations

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..metrics import JOBS_SUBMITTED
from ..models import ApiKey, Job, JobStatus
from ..schemas import JobCreate, JobRead, JobUpdate
from ..security import get_api_key_user

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


def _serialize(job: Job) -> dict:
    return {
        "id": job.id,
        "kind": job.kind,
        "status": job.status.value if isinstance(job.status, JobStatus) else str(job.status),
        "attempts": job.attempts,
        "payload": job.payload,
        "result": job.result,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "updated_at": job.updated_at.isoformat() if job.updated_at else None,
    }


@router.get("", response_model=list[JobRead])
def list_jobs(
    db: Session = Depends(get_db), api_key: ApiKey = Depends(get_api_key_user)
):
    jobs = (
        db.query(Job)
        .filter(Job.owner_hash == api_key.key_hash)
        .order_by(Job.created_at.desc())
        .limit(200)
        .all()
    )
    return [_serialize(j) for j in jobs]


@router.post("", status_code=201, response_model=JobRead)
def create_job(
    body: JobCreate,
    db: Session = Depends(get_db),
    api_key: ApiKey = Depends(get_api_key_user),
):
    job = Job(
        owner_hash=api_key.key_hash,
        kind=body.kind,
        payload=body.payload,
        status=JobStatus.queued,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    JOBS_SUBMITTED.labels(job.kind).inc()
    return _serialize(job)


@router.get("/{job_id}", response_model=JobRead)
def get_job(
    job_id: str,
    db: Session = Depends(get_db),
    api_key: ApiKey = Depends(get_api_key_user),
):
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_hash == api_key.key_hash)
        .first()
    )
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return _serialize(job)


@router.patch("/{job_id}", response_model=JobRead)
def update_job(
    job_id: str,
    status: str,
    result: Optional[str] = None,
    db: Session = Depends(get_db),
    api_key: ApiKey = Depends(get_api_key_user),
):
    job = (
        db.query(Job)
        .filter(Job.id == job_id, Job.owner_hash == api_key.key_hash)
        .first()
    )
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if status not in {"queued", "running", "succeeded", "failed"}:
        raise HTTPException(status_code=422, detail="Invalid status")
    job.status = status
    if result is not None:
        job.result = result
    db.commit()
    db.refresh(job)
    return _serialize(job)
