"""Background job worker: polls queued jobs and processes them."""

from __future__ import annotations

import threading
import time

from sqlalchemy.orm import Session

from .config import settings
from .db import SessionLocal
from .metrics import JOBS_FAILED, JOBS_SUCCEEDED
from .models import Job, JobStatus


def process_job(db: Session, job: Job) -> None:
    """Run one job. Echo processing is the default; real work goes here."""
    job.attempts += 1
    try:
        job.status = JobStatus.running
        db.commit()
        result = f"processed:{job.kind}:{job.payload[:64]}"
        job.result = result
        job.status = JobStatus.succeeded
        db.commit()
        JOBS_SUCCEEDED.labels(job.kind).inc()
    except Exception as exc:  # noqa: BLE001 - worker must not die on one bad job
        job.status = JobStatus.failed
        job.result = f"error:{exc}"
        db.commit()
        JOBS_FAILED.labels(job.kind).inc()


def _loop() -> None:
    while True:
        db = SessionLocal()
        try:
            job = (
                db.query(Job)
                .filter(Job.status == JobStatus.queued)
                .order_by(Job.created_at.asc())
                .with_for_update(skip_locked=True)
                .first()
            )
            if job is None:
                db.close()
                time.sleep(settings.worker_poll_seconds)
                continue
            process_job(db, job)
        except Exception:  # noqa: BLE001
            time.sleep(settings.worker_poll_seconds)
        finally:
            db.close()


def start_worker() -> threading.Thread:
    thread = threading.Thread(target=_loop, name="job-worker", daemon=True)
    thread.start()
    return thread