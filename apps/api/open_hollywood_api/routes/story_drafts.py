"""Manuscript reading, comparison, selection and bounded rewrite requests."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from open_hollywood_engine.secrets import SecretLeakError

from open_hollywood_api.dependencies import get_blueprint_workflow_service, get_workspace_store
from open_hollywood_api.services.blueprint_workflow import (
    BlueprintWorkflowRunError,
    BlueprintWorkflowService,
)
from open_hollywood_api.services.creative_preferences import CreativePreference, PreferenceChange
from open_hollywood_api.services.draft_passages import DraftError, PassageEdit
from open_hollywood_api.services.rewrite_scope import BranchScopeRequest, ScopePreview
from open_hollywood_api.services.story_drafts import (
    BranchRequest,
    DraftLibrary,
    ProducerNote,
    RewriteRequest,
    SavedPassageNote,
    SceneComparison,
    StoryDraft,
)
from open_hollywood_api.services.workspace import WorkspaceStore

router = APIRouter(prefix="/projects/{project_id}/drafts", tags=["story-drafts"])
Store = Annotated[WorkspaceStore, Depends(get_workspace_store)]


@contextmanager
def draft_errors() -> Iterator[None]:
    try:
        yield
    except SecretLeakError as exc:
        raise HTTPException(422, "The submitted text contains credential material.") from exc
    except (DraftError, BlueprintWorkflowRunError) as exc:
        raise HTTPException(409, str(exc)) from exc


@router.get("", operation_id="listStoryDrafts")
def list_drafts(project_id: UUID, store: Store) -> DraftLibrary:
    with draft_errors():
        return store.drafts.library(project_id)


@router.get("/{run_id}", operation_id="readStoryDraft")
def read_draft(project_id: UUID, run_id: UUID, store: Store) -> StoryDraft:
    with draft_errors():
        return store.drafts.read(project_id, run_id)


@router.get("/{run_id}/comparison/{earlier_id}", operation_id="compareStoryDrafts")
def compare_drafts(
    project_id: UUID, run_id: UUID, earlier_id: UUID, store: Store
) -> list[SceneComparison]:
    with draft_errors():
        return store.drafts.compare(project_id, earlier_id, run_id)


@router.get("/{run_id}/preferences", operation_id="listCreativePreferences")
def list_preferences(project_id: UUID, run_id: UUID, store: Store) -> list[CreativePreference]:
    with draft_errors():
        return store.drafts.preferences(project_id, run_id)


@router.put("/{run_id}/preferences/{preference_id}", operation_id="saveCreativePreference")
def update_preference(
    project_id: UUID, run_id: UUID, preference_id: UUID, change: PreferenceChange, store: Store
) -> CreativePreference:
    with draft_errors():
        return store.drafts.change_preference(project_id, run_id, preference_id, change)


@router.put("/{run_id}/selection", operation_id="selectStoryDraft")
def keep_draft(project_id: UUID, run_id: UUID, store: Store) -> UUID:
    with draft_errors():
        return store.drafts.select(project_id, run_id)


@router.put("/{run_id}/passage-notes/{note_id}", operation_id="savePassageNote")
def save_passage_note(
    project_id: UUID, run_id: UUID, note_id: UUID, note: ProducerNote, store: Store
) -> SavedPassageNote:
    with draft_errors():
        return store.drafts.note(project_id, run_id, note_id, note)


@router.put("/{run_id}/passage-edits/{request_id}", operation_id="editDraftPassage")
def edit_draft_passage(
    project_id: UUID, run_id: UUID, request_id: UUID, edit: PassageEdit, store: Store
) -> UUID:
    with draft_errors():
        return store.drafts.edit(project_id, run_id, request_id, edit)


@router.put("/{run_id}/rewrites/{request_id}", operation_id="commissionStoryRewrite")
def commission_rewrite(
    project_id: UUID, run_id: UUID, request_id: UUID, request: RewriteRequest, store: Store
) -> UUID:
    with draft_errors():
        return store.drafts.commission(project_id, run_id, request_id, request)


@router.post("/{run_id}/rewrite-scope", operation_id="previewRewriteScope")
def preview_rewrite_scope(
    project_id: UUID, run_id: UUID, request: RewriteRequest, store: Store
) -> ScopePreview:
    with draft_errors():
        return store.drafts.preview(project_id, run_id, request)


@router.post("/{run_id}/branch-scope/{review_id}", operation_id="reviewBranchScope")
def review_branch_scope(
    project_id: UUID, run_id: UUID, review_id: UUID, request: BranchScopeRequest, store: Store
) -> ScopePreview:
    with draft_errors():
        return store.drafts.branch_scope(project_id, run_id, review_id, request)


@router.put("/{run_id}/blueprint-branches/{request_id}", operation_id="revisitDraftBlueprint")
def revisit_draft_blueprint(
    project_id: UUID,
    run_id: UUID,
    request_id: UUID,
    request: BranchRequest,
    service: Annotated[BlueprintWorkflowService, Depends(get_blueprint_workflow_service)],
) -> UUID:
    with draft_errors():
        return service.revisit_draft(project_id, run_id, request_id, request)
