
from uuid import uuid4

from app.core.config import settings

def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_task(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Learn TestClient",
            "priority": 5
        }
    )

    assert response.status_code == 201

    created_task = response.json()

    assert created_task["title"] == "Learn TestClient"
    assert created_task["priority"] == 5
    assert created_task["status"] == "pending"


def test_invalid_priority(client):
    response = client.post(
        "/tasks",
        json={
            "title": "Learn TestClient",
            "priority": 10
        }
    )

    assert response.status_code == 422


def test_get_missing_task(client):
    response = client.get(
        f"/tasks/{uuid4()}"
    )

    assert response.status_code == 404


def test_invalid_status_transition(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Learn Agent"}
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "completed"}
    )

    assert response.status_code == 409


def test_delete_task(client):
    create_response = client.post(
        "/tasks",
        json={"title": "Learn DELETE"}
    )

    task_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/tasks/{task_id}"
    )

    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response = client.get(
        f"/tasks/{task_id}"
    )

    assert get_response.status_code == 404


def test_stats_and_count_share_repository(client):
    client.post(
        "/tasks",
        json={"title": "Task A"}
    )

    client.post(
        "/tasks",
        json={"title": "Task B"}
    )

    stats_response = client.get("/stats")
    count_response = client.get("/tasks/count")

    assert stats_response.status_code == 200
    assert count_response.status_code == 200

    assert stats_response.json()["total"] == 2
    assert count_response.json()["total"] == 2


def test_empty_repository(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_create_task_isolated(client):
    response = client.post(
        "/tasks",
        json={"title": "Test isolation"}
    )

    assert response.status_code == 201

    assert client.get("/tasks/count").json() == {
        "total": 1
    }


def test_new_repository_is_empty(client):
    assert client.get("/tasks/count").json() == {
        "total": 0
    }


def test_partial_update(client):
    # 1. 创建完整任务
    create_response = client.post(
        "/tasks",
        json={
            "title": "Learn Python",
            "description": "Day 6",
            "priority": 3,
            "tags": ["python"]
        }
    )

    assert create_response.status_code == 201

    created_task = create_response.json()

    task_id = created_task["id"]

    # 2. 只修改 priority
    update_response = client.patch(
        f"/tasks/{task_id}",
        json={"priority": 5}
    )

    assert update_response.status_code == 200

    updated_task = update_response.json()

    # 3. 验证其他字段保持不变
    expected_task = {
        **created_task,
        "priority": 5
    }

    assert updated_task == expected_task


def test_sort_and_pagination(client):
    # 1. 创建五个不同优先级的任务
    for priority in [3, 1, 5, 2, 4]:
        create_response = client.post(
            "/tasks",
            json={
                "title": f"Task {priority}",
                # 对比ts `Task ${priority}`
                "priority": priority
            }
        )

        assert create_response.status_code == 201

    # 2. 降序排序并分页
    response = client.get(
        "/tasks",
        params={
            "sort_by": "priority",
            "order": "desc",
            "offset": 1,
            "limit": 2
        }
    )

    assert response.status_code == 200

    # 3. 提取所有返回任务的 priority
    returned_tasks = response.json()

    returned_priorities = [
        task["priority"]
        for task in returned_tasks
    ]
    # 对比ts
    # const returnedPriorities = returnedTasks.map(
    #     task => task.priority
    # );


    # 4. 验证排序和分页结果
    assert returned_priorities == [4, 3]
    assert len(returned_tasks) == 2


# 创建失败任务
def create_failed_task(client) -> dict:

    create_response = client.post(
        "/tasks",
        json={"title": "Test failed task"}
    )

    assert create_response.status_code == 201

    created_task = create_response.json()

    task_id = created_task["id"]

    running_response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "running"}
    )

    assert running_response.status_code == 200

    failed_response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "failed"}
    )

    assert failed_response.status_code == 200

    return failed_response.json()



# 测试重试任务API
def test_retry_task_api(client, monkeypatch):

    monkeypatch.setattr(
        settings,
        "max_retry_count",
        3
    )

    failed_task = create_failed_task(client)

    task_id = failed_task["id"]

    response = client.post(
        f"/tasks/{task_id}/retry"
    )

    assert response.status_code == 200

    retried_task = response.json()

    assert retried_task == {
        **failed_task,
        "status": "pending",
        "retry_count": 1
    }

    get_response = client.get(
        f"/tasks/{task_id}"
    )

    assert get_response.status_code == 200
    assert get_response.json() == retried_task


# 测试状态API不能绕过重试限制
def test_status_api_cannot_bypass_retry_limit(
    client,
    monkeypatch
):
    monkeypatch.setattr(
        settings,
        "max_retry_count",
        1
    )

    failed_task = create_failed_task(client)

    task_id = failed_task["id"]

    # 通过普通状态接口完成第一次重试
    first_retry_response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "pending"}
    )

    assert first_retry_response.status_code == 200

    assert (
        first_retry_response.json()["retry_count"]
        == 1
    )

    # 模拟任务再次执行失败
    running_response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "running"}
    )

    assert running_response.status_code == 200

    failed_response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "failed"}
    )

    assert failed_response.status_code == 200

    # 普通状态接口不能继续重试
    status_response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "pending"}
    )

    assert status_response.status_code == 409

    # 专用重试接口也不能继续重试
    retry_response = client.post(
        f"/tasks/{task_id}/retry"
    )

    assert retry_response.status_code == 409

    # 验证任务数据未被修改
    unchanged_task = client.get(
        f"/tasks/{task_id}"
    ).json()

    assert unchanged_task["status"] == "failed"
    assert unchanged_task["retry_count"] == 1


# 测试任务更新保留重试计数
def test_task_updates_preserve_retry_count(
    client,
    monkeypatch
):
    monkeypatch.setattr(
        settings,
        "max_retry_count",
        3
    )

    failed_task = create_failed_task(client)

    task_id = failed_task["id"]

    retry_response = client.post(
        f"/tasks/{task_id}/retry"
    )

    assert retry_response.status_code == 200
    assert retry_response.json()["retry_count"] == 1

    # PUT 完整更新
    replace_response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Learn Docker",
            "priority": 5
        }
    )

    assert replace_response.status_code == 200

    replaced_task = replace_response.json()

    assert replaced_task["title"] == "Learn Docker"
    assert replaced_task["retry_count"] == 1

    # PATCH 局部更新
    update_response = client.patch(
        f"/tasks/{task_id}",
        json={"priority": 2}
    )

    assert update_response.status_code == 200

    updated_task = update_response.json()

    assert updated_task == {
        **replaced_task,
        "priority": 2
    }

# 测试重试待处理任务API
def test_retry_pending_task_api(client):

    create_response = client.post(
        "/tasks",
        json={"title": "Pending task"}
    )

    assert create_response.status_code == 201

    task_id = create_response.json()["id"]

    response = client.post(
        f"/tasks/{task_id}/retry"
    )

    assert response.status_code == 409


def test_retry_missing_task_api(client):

    missing_task_id = uuid4()

    response = client.post(
        f"/tasks/{missing_task_id}/retry"
    )

    assert response.status_code == 404


def test_retry_invalid_uuid_api(client):

    response = client.post(
        "/tasks/invalid-uuid/retry"
    )

    assert response.status_code == 422