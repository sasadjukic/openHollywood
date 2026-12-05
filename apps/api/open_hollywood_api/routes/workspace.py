"""Workspace routes for projects, chat, runs, artifacts, and versions."""

from typing import Annotated
from uuid import UUID

import anyio
from fastapi import APIRouter, Depends, HTTPException, Request, status

from open_hollywood_api.dependencies import get_blueprint_workflow_service, get_workspace_store
from open_hollywood_api.services import q013_inspector
from open_hollywood_api.services.blueprint_workflow import (
    BlueprintWorkflowRunError,
    BlueprintWorkflowService,
)
from open_hollywood_api.services.workspace import (
    WorkspaceArtifactVersionNotFoundError,
    WorkspaceProjectActiveError,
    WorkspaceProjectNotFoundError,
    WorkspaceProjectReferencedError,
    WorkspaceRequestConflictError,
    WorkspaceStore,
)
from open_hollywood_api.workspace_models import (
    ArtifactVersionDetail,
    CreateStoryProjectRequest,
    CreateStoryProjectResponse,
    ProjectList,
    ProjectSummary,
    ProjectWorkspace,
)

router = APIRouter(tags=["workspace"])
WorkspaceStoreDependency = Annotated[WorkspaceStore, Depends(get_workspace_store)]


@router.put(
    "/projects/{project_id}/blueprint-versions/{version_id}/continuations/{request_id}",
    operation_id="continueBlueprintVersion",
    response_model=UUID,
    responses={409: {"description": "The saved review is unavailable or the request conflicts"}},
)
def continue_blueprint_version(
    project_id: UUID,
    version_id: UUID,
    request_id: UUID,
    service: Annotated[BlueprintWorkflowService, Depends(get_blueprint_workflow_service)],
) -> UUID:
    """Open the exact blueprint and planning versions in a linked review attempt."""
    try:
        return service.queue_blueprint_continuation(project_id, version_id, request_id)
    except BlueprintWorkflowRunError as error:
        raise HTTPException(409, detail=str(error)) from error


@router.post(
    "/projects",
    operation_id="createStoryProject",
    response_model=CreateStoryProjectResponse,
    responses={409: {"description": "Request ID already used for another story"}},
    status_code=status.HTTP_201_CREATED,
    summary="Create a project and queue its Story Blueprint run",
)
async def create_story_project(
    request: CreateStoryProjectRequest,
    store: WorkspaceStoreDependency,
) -> CreateStoryProjectResponse:
    """Persist the user's first premise and its durable pending workflow run."""
    try:
        record = await anyio.to_thread.run_sync(
            lambda: store.create_story_project(
                request_id=request.request_id,
                premise=request.premise,
                title=request.title,
                attachment=request.attachment,
            )
        )
    except WorkspaceRequestConflictError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Request ID is already associated with a different story",
        ) from error
    return CreateStoryProjectResponse(
        project_id=record.project_id,
        workflow_run_id=record.workflow_run_id,
        status=record.status,
    )


@router.get(
    "/projects",
    operation_id="listProjects",
    response_model=ProjectList,
    summary="List locally persisted story projects",
)
async def list_projects(store: WorkspaceStoreDependency) -> ProjectList:
    """Return project navigation data ordered by recent activity."""
    records = await anyio.to_thread.run_sync(store.list_projects)
    return ProjectList(projects=[ProjectSummary.from_record(record) for record in records])


@router.delete(
    "/projects/{project_id}",
    operation_id="deleteStoryProject",
    responses={
        404: {"description": "Project not found"},
        409: {"description": "Project is active or referenced by another story"},
    },
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a stopped local story project",
)
async def delete_story_project(
    project_id: UUID,
    store: WorkspaceStoreDependency,
) -> None:
    """Remove one stopped story and its conversations, runs, and artifacts."""
    try:
        await anyio.to_thread.run_sync(store.delete_project, project_id)
    except WorkspaceProjectNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        ) from error
    except WorkspaceProjectActiveError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Stop the active workflow before deleting this story",
        ) from error
    except WorkspaceProjectReferencedError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Another story depends on this project's artifact versions",
        ) from error


@router.get(
    "/projects/{project_id}/workspace",
    operation_id="getProjectWorkspace",
    response_model=ProjectWorkspace,
    responses={404: {"description": "Project not found"}},
    summary="Load one persisted creative workspace",
)
async def get_project_workspace(
    project_id: UUID,
    request: Request,
    store: WorkspaceStoreDependency,
) -> ProjectWorkspace:
    """Load chat, workflow status, artifacts, and version metadata."""
    try:
        record = await anyio.to_thread.run_sync(
            store.get_project_workspace,
            project_id,
        )
    except WorkspaceProjectNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        ) from error
    # This chooses the display contract. Only the subsequent exact-version GET grants access.
    state = request.app.state
    service = getattr(state, "q013_inspector", None)
    use_q013 = isinstance(service, q013_inspector.Q013InspectorService) and (
        getattr(state, "q008_inspector", None) is None
        or service.database == q013_inspector.REGISTERED.path
    )
    return ProjectWorkspace.from_record(record, "Q013" if use_q013 else "Q008")


@router.get(
    "/artifact-versions/{artifact_version_id}",
    operation_id="getArtifactVersion",
    response_model=ArtifactVersionDetail,
    responses={404: {"description": "Artifact version not found"}},
    summary="Load immutable artifact content and provenance",
)
async def get_artifact_version(
    artifact_version_id: UUID,
    store: WorkspaceStoreDependency,
) -> ArtifactVersionDetail:
    """Return one version body, lineage, provider-safe provenance, and scores."""
    try:
        record = await anyio.to_thread.run_sync(
            store.get_artifact_version,
            artifact_version_id,
        )
    except WorkspaceArtifactVersionNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artifact version not found",
        ) from error
    return ArtifactVersionDetail.from_record(record)
