
from uuid import uuid4

import pytest

from app.core.config import settings

from app.core.exceptions import (
    TaskNotFoundError,
    TaskConflictError,
    TaskValidationError
)

from app.schemas.task import (
    TaskCreate,
    TaskUpdate
)

# pytest 看到测试函数的参数名，就会去 conftest.py 里找同名 fixture。

# 测试创建任务
def test_create_task(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    assert created_task["title"] == "Learn pytest"
    assert created_task["status"] == "pending"
    assert created_task["priority"] == 3

# 测试获取不存在的任务
def test_get_missing_task(task_service):
    with pytest.raises(TaskNotFoundError):
        task_service.get_task(uuid4())

# 测试更新任务优先级
def test_update_task_priority(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    updated_task = task_service.update_task(
        created_task["id"],
        TaskUpdate(priority=5)
    )

    assert updated_task["priority"] == 5
    assert updated_task["title"] == "Learn pytest"

# 测试不能将任务标题设置为空
def test_reject_null_title(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    with pytest.raises(TaskValidationError):
        task_service.update_task(
            created_task["id"],
            TaskUpdate(title=None)
        )

# 测试不能将任务状态从 pending 直接设置为 completed
def test_invalid_status_transition(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    with pytest.raises(TaskConflictError):
        task_service.update_task_status(
            created_task["id"],
            "completed"
        )

    unchanged_task = task_service.get_task(
        created_task["id"]
    )

    assert unchanged_task["status"] == "pending"

# 测试不能删除运行中的任务
def test_cannot_delete_running_task(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    task_id = created_task["id"]

    task_service.update_task_status(
        task_id,
        "running"
    )

    with pytest.raises(TaskConflictError):
        task_service.delete_task(task_id)

# 测试取消任务
def test_cancel_task(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    cancelled_task = task_service.update_task_status(
        created_task["id"],
        "cancelled"
    )

    assert cancelled_task["status"] == "cancelled"

# 测试不能修改已完成的任务
def test_cannot_edit_completed_task(task_service):
    created_task = task_service.create_task(
        TaskCreate(title="Learn pytest")
    )

    task_id = created_task["id"]

    # pending -> running
    task_service.update_task_status(
        task_id, "running"
    )

    # running -> completed
    task_service.update_task_status(
        task_id, "completed"
    )

    # 尝试修改已完成的任务
    with pytest.raises(TaskConflictError):
        task_service.update_task(
            task_id,
            TaskUpdate(priority=5)
        )
    # raises 对比 ts
    # expect(() => {
    #     taskService.updateTask(taskId, {
    #         priority: 5
    #     });
    # }).toThrow(TaskConflictError);

    # 验证原有数据没有被修改
    unchanged_task = task_service.get_task(task_id)

    assert unchanged_task["priority"] == 3
    assert unchanged_task["status"] == "completed"

# 测试重试失败的任务
def test_retry_failed_task(
    task_service,
    monkeypatch
):
    monkeypatch.setattr(
        settings,
        "max_retry_count",
        3
    )

    created_task = task_service.create_task(
        TaskCreate(title="Learn retry")
    )

    task_id = created_task["id"]

    assert created_task["retry_count"] == 0

    task_service.update_task_status(
        task_id,
        "running"
    )

    task_service.update_task_status(
        task_id,
        "failed"
    )

    retried_task = task_service.retry_task(
        task_id
    )

    assert retried_task["status"] == "pending"
    assert retried_task["retry_count"] == 1

    assert retried_task["title"] == "Learn retry"

    saved_task = task_service.get_task(task_id)

    assert saved_task == retried_task


# 测试不能重试非失败状态的任务
@pytest.mark.parametrize(
    "target_status",
    [
        "pending",
        "running",
        "completed",
        "cancelled"
    ]
)
def test_cannot_retry_non_failed_task(
    task_service,
    target_status
):
    created_task = task_service.create_task(
        TaskCreate(title="Test invalid retry")
    )

    task_id = created_task["id"]

    if target_status == "running":
        task_service.update_task_status(
            task_id,
            "running"
        )

    elif target_status == "completed":
        task_service.update_task_status(
            task_id,
            "running"
        )

        task_service.update_task_status(
            task_id,
            "completed"
        )

    elif target_status == "cancelled":
        task_service.update_task_status(
            task_id,
            "cancelled"
        )

    with pytest.raises(TaskConflictError):
        task_service.retry_task(task_id)

    unchanged_task = task_service.get_task(
        task_id
    )

    assert unchanged_task["status"] == target_status
    assert unchanged_task["retry_count"] == 0


# 测试最大重试次数
def test_max_retry_count(
    task_service,
    monkeypatch
):
    monkeypatch.setattr(
        settings,
        "max_retry_count",
        3
    )

    created_task = task_service.create_task(
        TaskCreate(title="Test retry limit")
    )

    task_id = created_task["id"]

    for expected_retry_count in range(1, 4):

        task_service.update_task_status(
            task_id,
            "running"
        )

        task_service.update_task_status(
            task_id,
            "failed"
        )

        retried_task = task_service.retry_task(
            task_id
        )

        assert retried_task["status"] == "pending"

        assert (
            retried_task["retry_count"]
            == expected_retry_count
        )

    task_service.update_task_status(
        task_id,
        "running"
    )

    task_service.update_task_status(
        task_id,
        "failed"
    )

    with pytest.raises(TaskConflictError):
        task_service.retry_task(task_id)

    unchanged_task = task_service.get_task(
        task_id
    )

    assert unchanged_task["retry_count"] == 3
    assert unchanged_task["status"] == "failed"

# 测试重试禁用
def test_retry_disabled(
    task_service,
    monkeypatch
):
    monkeypatch.setattr(
        settings,
        "max_retry_count",
        0
    )

    created_task = task_service.create_task(
        TaskCreate(title="Retry disabled")
    )

    task_id = created_task["id"]

    task_service.update_task_status(
        task_id,
        "running"
    )

    task_service.update_task_status(
        task_id,
        "failed"
    )

    with pytest.raises(TaskConflictError):
        task_service.retry_task(task_id)

    unchanged_task = task_service.get_task(
        task_id
    )

    assert unchanged_task["status"] == "failed"
    assert unchanged_task["retry_count"] == 0

# 测试重试不存在的任务
def test_retry_missing_task(task_service):
    missing_task_id = uuid4()

    with pytest.raises(TaskNotFoundError):
        task_service.retry_task(
            missing_task_id
        )