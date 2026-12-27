import pytest

from fastapi.testclient import TestClient

from app.dependencies import get_task_service
from app.main import app

from app.repositories.json_task_repository import (
    JsonTaskRepository
)

from app.services.task_service import TaskService


# 重新创建 Repository 和 Service，模拟应用重新加载数据
@pytest.fixture
def reload_service(tmp_path, monkeypatch):
    data_file = tmp_path / "tasks.json"

    def reload():
        repository = JsonTaskRepository(data_file)

        service = TaskService(repository)

        # 覆盖 FastAPI 默认依赖
        monkeypatch.setitem(
            app.dependency_overrides,
            get_task_service,
            lambda: service
        )

    # 首次初始化
    reload()

    # 返回函数，供测试过程中重新调用
    return reload


# 创建使用 JSON Repository 的测试客户端
@pytest.fixture
def json_client(reload_service):
    with TestClient(app) as client:
        yield client


# 创建测试任务并返回任务的 API 地址
@pytest.fixture
def task_url(json_client):
    response = json_client.post(
        "/tasks",
        json={
            "title": "学习持久化"
        }
    )

    assert response.status_code == 201

    task_id = response.json()["id"]

    return f"/tasks/{task_id}"


# 测试创建任务后重新加载
def test_create_and_reload(
    json_client,
    reload_service,
    task_url
):
    reload_service()

    response = json_client.get(task_url)

    assert response.status_code == 200

    assert response.json()["title"] == (
        "学习持久化"
    )


# 测试修改任务后重新加载
def test_update_and_reload(
    json_client,
    reload_service,
    task_url
):
    response = json_client.patch(
        task_url,
        json={
            "priority": 5
        }
    )

    assert response.status_code == 200

    # 重新创建 Repository，从 JSON 文件恢复数据
    reload_service()

    restored = json_client.get(task_url)

    assert restored.status_code == 200

    assert restored.json()["priority"] == 5

    # 确保更新没有重复创建任务
    assert json_client.get(
        "/tasks/count"
    ).json() == {
        "total": 1
    }


# 测试任务状态、重试次数和统计数据持久化
def test_retry_and_reload(
    json_client,
    reload_service,
    task_url
):
    # pending -> running -> failed
    for status in ("running", "failed"):
        response = json_client.patch(
            f"{task_url}/status",
            json={
                "status": status
            }
        )

        assert response.status_code == 200

    # failed -> retry -> pending
    retry_response = json_client.post(
        f"{task_url}/retry"
    )

    assert retry_response.status_code == 200

    reload_service()

    restored = json_client.get(task_url)

    assert restored.status_code == 200

    assert restored.json()["status"] == "pending"

    assert restored.json()["retry_count"] == 1

    # 验证统计数据
    stats = json_client.get("/stats").json()

    assert stats["pending"] == 1

    assert stats["failed"] == 0


# 测试删除任务后重新加载
def test_delete_and_reload(
    json_client,
    reload_service,
    task_url
):
    response = json_client.delete(task_url)

    assert response.status_code == 204

    reload_service()

    # 确认删除的任务不会重新出现
    restored = json_client.get(task_url)

    assert restored.status_code == 404

    assert json_client.get(
        "/tasks"
    ).json() == []