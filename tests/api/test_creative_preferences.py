"""Project and branch boundaries for remembered creative direction."""

from uuid import UUID, uuid4

import pytest
from open_hollywood_api.persistence.models import Project, WorkflowRun
from open_hollywood_api.services.creative_preferences import (
    PreferenceChange,
    PreferenceValue,
    SceneException,
    freeze_preferences,
    save_preference,
    visible_preferences,
)
from open_hollywood_api.services.draft_passages import DraftError
from sqlalchemy import Engine
from sqlalchemy.orm import Session


def _run(session: Session, project_id: UUID, parent: WorkflowRun | None = None) -> WorkflowRun:
    run = WorkflowRun(
        project_id=project_id,
        workflow_name="scene_production",
        graph_version="test",
        parent_workflow_run_id=parent.id if parent else None,
        input_state={"producer_edit": {"protected": {}}} if parent else {},
    )
    session.add(run)
    session.flush()
    return run


def test_independent_projects_and_sibling_drafts(database_engine: Engine) -> None:
    with Session(database_engine) as s:
        a, b = Project(name="A"), Project(name="B")
        s.add_all([a, b])
        s.flush()
        root, other = _run(s, a.id), _run(s, b.id)
        left, right = _run(s, a.id, root), _run(s, a.id, root)
        later = _run(s, a.id, left)
        key, note_id = uuid4(), uuid4()
        change = PreferenceChange(
            expected_version=0,
            source_note_id=note_id,
            value=PreferenceValue(scope="branch", text="Leave a pause.", scene_id="platform"),
        )
        with pytest.raises(DraftError, match="saved note"):
            save_preference(s, left, key, change, {"platform"}, set())
        saved = save_preference(s, left, key, change, {"platform"}, {note_id})
        assert (
            visible_preferences(s, root)
            == visible_preferences(s, right)
            == visible_preferences(s, other)
            == []
        )
        assert visible_preferences(s, later) == [saved]
        assert (
            save_preference(
                s,
                left,
                key,
                change.model_copy(update={"expected_version": 1}),
                {"platform"},
                {note_id},
            )
            == saved
        )
        assert not freeze_preferences(s, later, ["station"])
        assert freeze_preferences(s, later, ["platform"]) == [saved.model_dump(mode="json")]
        with pytest.raises(DraftError, match="branch"):
            save_preference(s, right, key, change, {"platform"}, {note_id})
        independent = save_preference(
            s,
            other,
            key,
            PreferenceChange(
                expected_version=0, value=PreferenceValue(text="Keep the sound of rain.")
            ),
            set(),
            set(),
        )
        assert visible_preferences(s, other) == [independent]
        assert visible_preferences(s, later) == [saved]


def test_active_limit_retirement_restore_and_missing_scene(database_engine: Engine) -> None:
    with Session(database_engine) as s:
        project = Project(name="At the station")
        s.add(project)
        s.flush()
        run = _run(s, project.id)
        change = PreferenceChange(
            expected_version=0,
            value=PreferenceValue(
                text="Use dialogue.", exception=SceneException(scene_id="platform")
            ),
        )
        with pytest.raises(DraftError, match="scene"):
            save_preference(s, run, uuid4(), change, {"lobby"}, set())
        keys = [uuid4() for _ in range(7)]
        for key in keys[:6]:
            save_preference(s, run, key, change, {"platform"}, set())
        with pytest.raises(DraftError, match="six"):
            save_preference(s, run, keys[-1], change, {"platform"}, set())
        assert not freeze_preferences(s, run, ["platform"])
        earlier = freeze_preferences(s, run, ["lobby"])
        retired = PreferenceChange(
            expected_version=1, value=change.value.model_copy(update={"retired": True})
        )
        save_preference(s, run, keys[0], retired, {"lobby"}, set())
        assert len(earlier) == 6 and len(freeze_preferences(s, run, ["lobby"])) == 5
        restored = save_preference(
            s,
            run,
            keys[0],
            PreferenceChange(expected_version=2, value=change.value),
            {"platform"},
            set(),
        )
        assert restored.version == 3 and len(freeze_preferences(s, run, ["lobby"])) == 6
