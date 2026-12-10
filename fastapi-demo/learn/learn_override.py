from fastapi.testclient import TestClient

from app.main import app
from app.dependencies import get_task_service

from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService


test_repository = TaskRepository()

test_service = TaskService(test_repository)


def override_task_service():
    return test_service


app.dependency_overrides[
    get_task_service
] = override_task_service


try:
    with TestClient(app) as client:
        response = client.post(
            "/tasks",
            json={"title": "Learn dependency override"}
        )

        print(response.status_code)

        print(test_service.get_stats())

finally:
    app.dependency_overrides.pop(
        get_task_service,
        None
    )