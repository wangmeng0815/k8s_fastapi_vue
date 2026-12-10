# conftest.py 是 pytest 用来提供公共测试配置和 Fixture 的特殊文件。
# Service 通过构造函数获取 Repository，Router 通过 Depends 获取 Service。 
import pytest

from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService

from fastapi.testclient import TestClient
from app.main import app
from app.dependencies import get_task_service


@pytest.fixture
def repository():
    return TaskRepository()


@pytest.fixture
def task_service(repository):
    return TaskService(repository)


@pytest.fixture
def client(task_service):

    def override_task_service():
        return task_service

    # dependency_overrides：告诉 FastAPI 使用测试环境的 Service，而不是正常的 Service。
    app.dependency_overrides[
        get_task_service
    ] = override_task_service

    # yield：在这个 Fixture 中，yield 前面的代码负责初始化，yield 将 client 提供给测试函数，测试结束后再执行后续清理。
    try:
        with TestClient(app) as test_client:
            yield test_client

    # finally：保证测试结束时清除依赖覆盖，避免影响其他测试。
    finally:
        app.dependency_overrides.pop(
            get_task_service,
            None
        )