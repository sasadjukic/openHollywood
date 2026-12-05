"""Human-decision route for the mandatory Story Blueprint interrupt."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from open_hollywood_engine.secrets import SecretLeakError

from open_hollywood_api.blueprint_models import (
    BlueprintDecisionRequest,
    BlueprintDecisionResponse,
    BlueprintLoglineEdit,
)
from open_hollywood_api.dependencies import get_blueprint_workflow_service
from open_hollywood_api.services.blueprint_workflow import (
    BlueprintWorkflowRunError,
    BlueprintWorkflowService,
)
from open_hollywood_api.services.planning_edits import BlueprintPlanningEdit

router = APIRouter(
    prefix="/workflow-runs/{workflow_run_id}",
    tags=["blueprint-decisions"],
)
BlueprintServiceDependency = Annotated[
    BlueprintWorkflowService,
    Depends(get_blueprint_workflow_service),
]


@router.post(
    "/decisions",
    operation_id="submitBlueprintDecision",
    response_model=BlueprintDecisionResponse,
    responses={
        404: {"description": "Workflow run not found"},
        409: {"description": "Decision conflicts with durable workflow state"},
        503: {"description": "Workflow execution service is unavailable"},
    },
    summary="Resolve the active Story Blueprint human interrupt",
)
async def submit_blueprint_decision(
    workflow_run_id: UUID,
    request: BlueprintDecisionRequest,
    service: BlueprintServiceDependency,
) -> BlueprintDecisionResponse:
    """Apply an idempotent approve, revise, reject, or fork command."""
    try:
        result = await service.resume(workflow_run_id, request.to_domain())
    except BlueprintWorkflowRunError as error:
        if str(error).startswith("unknown workflow run"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Workflow run not found",
            ) from error
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        ) from error
    except SecretLeakError as error:
        raise HTTPException(422, detail="The decision contains credential material.") from error
    return BlueprintDecisionResponse.from_domain(result)


@router.put("/blueprint/logline", operation_id="saveBlueprintLogline", response_model=UUID)
def save_blueprint_logline(
    workflow_run_id: UUID, request: BlueprintLoglineEdit, service: BlueprintServiceDependency
) -> UUID:
    """Save a local human revision and return its immutable version ID."""
    try:
        return service.edit_logline(
            workflow_run_id, request.interrupt_id, request.parent_version_id, request.logline
        )
    except BlueprintWorkflowRunError as error:
        code = 404 if str(error).startswith("unknown workflow run") else 409
        raise HTTPException(code, detail=str(error)) from error
    except SecretLeakError as error:
        raise HTTPException(422, detail="The logline contains credential material.") from error


@router.put("/blueprint/planning", operation_id="saveBlueprintPlanningField", response_model=UUID)
def save_blueprint_planning_field(
    workflow_run_id: UUID, request: BlueprintPlanningEdit, service: BlueprintServiceDependency
) -> UUID:
    """Commit a producer's field edit and return the assembled blueprint version."""
    try:
        return service.edit_planning_field(workflow_run_id, request)
    except BlueprintWorkflowRunError as error:
        code = 404 if str(error).startswith("unknown workflow run") else 409
        raise HTTPException(code, detail=str(error)) from error
    except SecretLeakError as error:
        raise HTTPException(422, detail="The edit contains credential material.") from error
