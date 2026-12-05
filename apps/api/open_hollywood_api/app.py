"""FastAPI application factory."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from open_hollywood_engine.models import OllamaGateway, OllamaHost, OpenAIGateway
from open_hollywood_engine.secrets import EnvironmentSecretStore, ModelSecret
from sqlalchemy import Engine

from open_hollywood_api.app_metadata import API_VERSION
from open_hollywood_api.persistence.database import (
    create_session_factory,
    create_sqlite_engine,
    database_path_from_environment,
)
from open_hollywood_api.routes.artifact_provenance import router as artifact_provenance_router
from open_hollywood_api.routes.blueprint_decisions import router as blueprint_decisions_router
from open_hollywood_api.routes.exports import router as exports_router
from open_hollywood_api.routes.health import router as health_router
from open_hollywood_api.routes.model_profiles import router as model_profiles_router
from open_hollywood_api.routes.q008_inspector import router as q008_inspector_router
from open_hollywood_api.routes.q013_inspector import router as q013_inspector_router
from open_hollywood_api.routes.run_controls import router as run_controls_router
from open_hollywood_api.routes.story_drafts import router as story_drafts_router
from open_hollywood_api.routes.workflow_events import router as workflow_events_router
from open_hollywood_api.routes.workspace import router as workspace_router
from open_hollywood_api.services.artifact_provenance import ArtifactProvenanceService
from open_hollywood_api.services.blueprint_workflow import BlueprintWorkflowService
from open_hollywood_api.services.exports import ProjectExportStore
from open_hollywood_api.services.model_profiles import (
    CatalogSource,
    ModelCatalogService,
    ModelProfileStore,
)
from open_hollywood_api.services.q008_inspector import Q008InspectorService, Q008Reader
from open_hollywood_api.services.q013_inspector import Q013InspectorService, Q013Reader
from open_hollywood_api.services.workflow_commands import WorkflowCommandService
from open_hollywood_api.services.workflow_events import WorkflowEventStore
from open_hollywood_api.services.workspace import WorkspaceStore

LOCAL_WEB_ORIGINS = (
    "http://127.0.0.1:5173",
    "http://localhost:5173",
)


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Own application startup and shutdown resources."""
    owned_engine: Engine | None = None
    owns_event_store = application.state.workflow_event_store is None
    owns_workspace_store = application.state.workspace_store is None
    owns_project_export_store = application.state.project_export_store is None
    owns_model_profile_store = application.state.model_profile_store is None
    owns_model_catalog_service = application.state.model_catalog_service is None
    owns_provenance_service = (
        owns_workspace_store and application.state.artifact_provenance_service is None
    )
    if (
        owns_event_store
        or owns_workspace_store
        or owns_project_export_store
        or owns_model_profile_store
    ):
        database_path = database_path_from_environment().absolute()
        owned_engine = create_sqlite_engine(database_path)
        session_factory = create_session_factory(owned_engine)
        if owns_event_store:
            application.state.workflow_event_store = WorkflowEventStore(session_factory)
        if owns_workspace_store:
            application.state.workspace_store = WorkspaceStore(session_factory)
            if application.state.q008_reader is not None:
                application.state.q008_inspector = Q008InspectorService(
                    database_path, application.state.q008_reader
                )
            if application.state.q013_reader is not None:
                application.state.q013_inspector = Q013InspectorService(
                    database_path, application.state.q013_reader
                )
        if owns_provenance_service:
            application.state.artifact_provenance_service = ArtifactProvenanceService(database_path)
        if owns_project_export_store:
            application.state.project_export_store = ProjectExportStore(session_factory)
        if owns_model_profile_store:
            application.state.model_profile_store = ModelProfileStore(session_factory)
    if owns_model_catalog_service:
        secret_store = EnvironmentSecretStore()
        cloud_api_key = secret_store.get(ModelSecret.OLLAMA_API_KEY)
        application.state.model_catalog_service = ModelCatalogService(
            (
                CatalogSource(
                    key="ollama_local",
                    label="Ollama on this device",
                    gateway=OllamaGateway(timeout_seconds=10),
                ),
                CatalogSource(
                    key="openai",
                    label="OpenAI",
                    provider="openai",
                    gateway=(
                        OpenAIGateway(secret_store=secret_store, timeout_seconds=10)
                        if secret_store.get(ModelSecret.OPENAI_API_KEY) is not None
                        else None
                    ),
                    unavailable_detail="Set OPENAI_OH_KEY in the API/worker process environment.",
                ),
                CatalogSource(
                    key="ollama_cloud",
                    label="Ollama Cloud",
                    gateway=(
                        OllamaGateway(
                            host=OllamaHost.CLOUD,
                            api_key=cloud_api_key,
                            timeout_seconds=10,
                        )
                        if cloud_api_key is not None
                        else None
                    ),
                    unavailable_detail=(
                        "Set OLLAMA_API_KEY for direct cloud discovery, or use "
                        "cloud models advertised by a signed-in local Ollama."
                    ),
                ),
            )
        )
    try:
        yield
    finally:
        if owns_model_catalog_service:
            await application.state.model_catalog_service.close()
            application.state.model_catalog_service = None
        if owned_engine is not None:
            owned_engine.dispose()
            if owns_provenance_service:
                application.state.artifact_provenance_service = None
            if owns_event_store:
                application.state.workflow_event_store = None
            if owns_workspace_store:
                application.state.q008_inspector = None
                application.state.q013_inspector = None
                application.state.workspace_store = None
            if owns_project_export_store:
                application.state.project_export_store = None
            if owns_model_profile_store:
                application.state.model_profile_store = None


def create_app(
    workflow_event_store: WorkflowEventStore | None = None,
    blueprint_workflow_service: BlueprintWorkflowService | None = None,
    workspace_store: WorkspaceStore | None = None,
    project_export_store: ProjectExportStore | None = None,
    model_profile_store: ModelProfileStore | None = None,
    model_catalog_service: ModelCatalogService | None = None,
    workflow_command_service: WorkflowCommandService | None = None,
    artifact_provenance_service: ArtifactProvenanceService | None = None,
    q008_reader: Q008Reader | None = None,
    q013_reader: Q013Reader | None = None,
) -> FastAPI:
    """Build the API application without starting process-level side effects."""
    application = FastAPI(
        title="Open Hollywood API",
        summary="Local API for the Open Hollywood creative-writing workspace.",
        version=API_VERSION,
        lifespan=lifespan,
    )
    application.state.workflow_event_store = workflow_event_store
    application.state.blueprint_workflow_service = blueprint_workflow_service
    application.state.workflow_command_service = workflow_command_service
    application.state.workspace_store = workspace_store
    application.state.q013_reader = q013_reader
    application.state.q013_inspector = None
    application.state.q008_reader = q008_reader
    application.state.q008_inspector = None
    application.state.artifact_provenance_service = artifact_provenance_service
    application.state.project_export_store = project_export_store
    application.state.model_profile_store = model_profile_store
    application.state.model_catalog_service = model_catalog_service
    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(LOCAL_WEB_ORIGINS),
        allow_credentials=False,
        allow_methods=["DELETE", "GET", "POST", "PUT"],
        allow_headers=["Accept", "Content-Type", "Last-Event-ID"],
    )
    application.include_router(health_router, prefix="/api/v1")
    application.include_router(workflow_events_router, prefix="/api/v1")
    application.include_router(blueprint_decisions_router, prefix="/api/v1")
    application.include_router(workspace_router, prefix="/api/v1")
    application.include_router(artifact_provenance_router, prefix="/api/v1")
    application.include_router(q008_inspector_router, prefix="/api/v1")
    application.include_router(q013_inspector_router, prefix="/api/v1")
    application.include_router(exports_router, prefix="/api/v1")
    application.include_router(story_drafts_router, prefix="/api/v1")
    application.include_router(model_profiles_router, prefix="/api/v1")
    application.include_router(run_controls_router, prefix="/api/v1")
    return application


def create_q008_readonly_app(reader: Q008Reader) -> FastAPI:
    """Serve the sealed operator workspace without registering any workspace write routes."""
    application = FastAPI(title="Open Hollywood read-only Q008 assessment", version=API_VERSION)
    application.state.q008_inspector = Q008InspectorService(
        database_path_from_environment(), reader
    )
    application.add_middleware(
        CORSMiddleware, allow_origins=list(LOCAL_WEB_ORIGINS), allow_methods=["GET"]
    )
    application.include_router(q008_inspector_router, prefix="/api/v1")
    return application


def create_q013_readonly_app(database: Path, reader: Q013Reader) -> FastAPI:
    """Serve only the Q013 assessment GET for the configured workspace."""
    application = FastAPI(title="Open Hollywood read-only Q013 assessment", version=API_VERSION)
    application.state.q013_inspector = Q013InspectorService(database, reader)
    application.add_middleware(
        CORSMiddleware, allow_origins=list(LOCAL_WEB_ORIGINS), allow_methods=["GET"]
    )
    application.include_router(q013_inspector_router, prefix="/api/v1")
    return application


app = create_app()
