import json

from uuid import UUID, uuid4

import pytest

from pydantic import ValidationError

from app.repositories.json_task_repository import (
    JsonTaskRepository
)


@pytest.fixture
def data_file(tmp_path):
    return tmp_path / "tasks.json"


@pytest.fixture
def json_repository(data_file):
    return JsonTaskRepository(data_file)


@pytest.fixture
def sample_task():
    return {
        "id": uuid4(),
        "title": "Learn JSON Storage",
        "description": "学习 JSON 文件持久化",
        "priority": 5,
        "tags": ["python", "docker"],
        "status": "pending",
        "retry_count": 0
    }


def test_missing_file_returns_empty_list(
    json_repository,
    data_file
):
    assert not data_file.exists()

    assert json_repository.find_all() == []


def test_save_creates_json_file(
    json_repository,
    data_file,
    sample_task
):
    json_repository.save(sample_task)

    assert data_file.exists()

    tasks = json.loads(
        data_file.read_text(
            encoding="utf-8"
        )
    )

    assert len(tasks) == 1

    assert tasks[0]["id"] == str(
        sample_task["id"]
    )

    assert tasks[0]["title"] == (
        sample_task["title"]
    )

    assert tasks[0]["description"] == (
        sample_task["description"]
    )


def test_reload_restores_task(
    json_repository,
    data_file,
    sample_task
):
    json_repository.save(sample_task)

    new_repository = JsonTaskRepository(
        data_file
    )

    restored_task = new_repository.find_by_id(
        sample_task["id"]
    )

    assert restored_task is not None

    assert restored_task == sample_task


def test_reload_restores_uuid(
    json_repository,
    data_file,
    sample_task
):
    json_repository.save(sample_task)

    new_repository = JsonTaskRepository(
        data_file
    )

    restored_tasks = new_repository.find_all()

    assert len(restored_tasks) == 1

    assert isinstance(
        restored_tasks[0]["id"],
        UUID
    )


def test_update_is_persisted(
    json_repository,
    data_file,
    sample_task
):
    json_repository.save(sample_task)

    updated_task = {
        **sample_task,
        "title": "Updated Task",
        "priority": 2
    }

    json_repository.save(updated_task)

    new_repository = JsonTaskRepository(
        data_file
    )

    restored_tasks = new_repository.find_all()

    assert len(restored_tasks) == 1

    assert restored_tasks[0]["title"] == (
        "Updated Task"
    )

    assert restored_tasks[0]["priority"] == 2


def test_delete_is_persisted(
    json_repository,
    data_file,
    sample_task
):
    json_repository.save(sample_task)

    deleted = json_repository.delete(
        sample_task["id"]
    )

    assert deleted is True

    new_repository = JsonTaskRepository(
        data_file
    )

    assert new_repository.find_all() == []

def test_delete_missing_task(
    json_repository
):
    deleted = json_repository.delete(
        uuid4()
    )

    assert deleted is False


def test_invalid_json_raises_error(
    data_file
):
    data_file.write_text(
        "{invalid json",
        encoding="utf-8"
    )

    with pytest.raises(
        json.JSONDecodeError
    ):
        JsonTaskRepository(data_file)


def test_invalid_top_level_raises_error(
    data_file
):
    data_file.write_text(
        '{"tasks": []}',
        encoding="utf-8"
    )

    with pytest.raises(
        ValueError,
        match="tasks.json must contain a list"
    ):
        JsonTaskRepository(data_file)


def test_invalid_task_raises_error(
    data_file
):
    data_file.write_text(
        '[{"id": 1, "title": "Invalid Task"}]',
        encoding="utf-8"
    )

    with pytest.raises(
        ValidationError
    ):
        JsonTaskRepository(data_file)


def test_save_failure_keeps_memory_data(
    json_repository,
    sample_task,
    data_file,
    monkeypatch
):
    json_repository.save(sample_task)

    def fake_save_tasks(tasks):
        raise OSError("Disk is full")

    monkeypatch.setattr(
        json_repository,
        "_save_tasks",
        fake_save_tasks
    )

    updated_task = {
        **sample_task,
        "priority": 1
    }

    with pytest.raises(
        OSError,
        match="Disk is full"
    ):
        json_repository.save(updated_task)

    restored_task = json_repository.find_by_id(
        sample_task["id"]
    )

    assert restored_task == sample_task

    assert restored_task["priority"] == 5

    new_repository = JsonTaskRepository(
        data_file
    )

    assert new_repository.find_by_id(
        sample_task["id"]
    ) == sample_task


def test_replace_failure_keeps_original_file(
    json_repository,
    sample_task,
    data_file,
    monkeypatch
):
    json_repository.save(sample_task)

    original_content = data_file.read_text(
        encoding="utf-8"
    )

    def fake_replace(source, target):
        raise OSError("Replace failed")

    updated_task = {
        **sample_task,
        "priority": 1
    }

    with monkeypatch.context() as patch:
        patch.setattr(
            "app.repositories.json_task_repository.os.replace",
            fake_replace
        )

        with pytest.raises(
            OSError,
            match="Replace failed"
        ):
            json_repository.save(updated_task)

    current_content = data_file.read_text(
        encoding="utf-8"
    )

    assert current_content == original_content

    assert json_repository.find_by_id(
        sample_task["id"]
    ) == sample_task

    temporary_files = list(
        data_file.parent.glob(".tasks-*.tmp")
    )

    assert temporary_files == []