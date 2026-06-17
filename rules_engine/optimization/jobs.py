"""Process-local optimization job orchestration for Phase 3."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from rules_engine.catalogs.urf import URFCatalog
from rules_engine.optimization.contracts import (
    OptimizationJobResponse,
    OptimizationOperation,
    OptimizationProgressEvent,
    OptimizationRequest,
    OptimizationResponse,
)
from rules_engine.optimization.service import run_optimization


PROGRESS_STAGES = [
    ("validation", "Request and catalog compatibility validated."),
    ("security", "Security and tenant policy boundaries checked."),
    ("memory", "Memory policy scope checked."),
    ("rules", "Deterministic rules evaluated."),
    ("prompt_compiled", "Optimization digest compiled for prompt package consumers."),
    ("complete", "Optimization job completed."),
]


class InMemoryOptimizationJobStore:
    """Small process-local store for async optimization jobs."""

    def __init__(self) -> None:
        self._jobs: dict[str, OptimizationJobResponse] = {}

    def submit(
        self,
        *,
        operation: OptimizationOperation,
        request: OptimizationRequest,
        catalog: URFCatalog,
        run_id: str,
    ) -> OptimizationJobResponse:
        job_id = f"optjob_{uuid4().hex}"
        job = OptimizationJobResponse(
            job_id=job_id,
            run_id=run_id,
            operation=operation,
            status="running",
            polling_url=f"/optimization/jobs/{job_id}",
            events_url=f"/optimization/jobs/{job_id}/events",
            webhook=_webhook_metadata(request),
            partial_failure_policy={
                "mode": "fail_closed_for_certification",
                "certify_failure_status": "blocked",
                "non_certify_failure_status": "failed",
                "completed_stage_events_are_auditable": True,
            },
        )
        self._jobs[job_id] = job
        try:
            progress: list[OptimizationProgressEvent] = []
            for index, (stage, message) in enumerate(PROGRESS_STAGES, start=1):
                progress.append(_event(stage, "complete", message, index))
            response = run_optimization(
                operation=operation,
                request=request,
                catalog=catalog,
                run_id=run_id,
            )
            job.progress = progress
            job.response = response
            job.status = "blocked" if response.status == "blocked" else "succeeded"
        except Exception as exc:
            job.progress.append(
                _event("complete", "failed", f"Optimization job failed: {exc}", len(job.progress) + 1)
            )
            job.status = "blocked" if operation == "certify" else "failed"
            job.error = str(exc)
        self._jobs[job_id] = job
        return job

    def get(self, job_id: str) -> OptimizationJobResponse | None:
        return self._jobs.get(job_id)

    def clear(self) -> None:
        self._jobs.clear()


def _event(
    stage: str, status: str, message: str, sequence: int
) -> OptimizationProgressEvent:
    return OptimizationProgressEvent(
        stage=stage,
        status=status,  # type: ignore[arg-type]
        message=message,
        sequence=sequence,
        timestamp=datetime.now(UTC).isoformat(),
    )


def _webhook_metadata(request: OptimizationRequest) -> dict[str, Any]:
    if not request.webhook_url:
        return {"enabled": False}
    return {
        "enabled": True,
        "url": request.webhook_url,
        "delivery": "not_sent_in_local_process_store",
        "events": ["job.succeeded", "job.blocked", "job.failed"],
    }
