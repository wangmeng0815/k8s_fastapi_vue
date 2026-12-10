from app.core.config import settings
from uuid import UUID

from fastapi import APIRouter, Query, Response, Depends

from app.core.constants import (
    TaskStatus,
    SortBy,
    SortOrder
)

from app.schemas.task import (
    TaskCreate,
    TaskReplace,
    TaskUpdate,
    TaskStatusUpdate,
    TaskResponse,
    TaskCountResponse,
    # TaskStatsResponse
)

from app.dependencies import TaskServiceDep
# from app.dependencies import get_task_service
# from app.services.task_service import TaskService

# from app.dependencies import task_service


# from app.repositories.task_repository import (
#     TaskRepository
# )
# from app.services.task_service import TaskService
# repository = TaskRepository()
# task_service = TaskService(repository)

router = APIRouter(tags=["Tasks"])

@router.post(
    "/tasks",
    status_code=201,
    response_model=TaskResponse
)
def create_task(
    task: TaskCreate,
    service: TaskServiceDep
):
    return service.create_task(task)


@router.get(
    "/tasks",
    response_model=list[TaskResponse]
)
def list_tasks( 
    service: TaskServiceDep,
    status: TaskStatus | None = None,
    priority: int | None = Query(
        default=None,
        ge=1,
        le=5
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=settings.max_page_size
    ),
    offset: int = Query(
        default=0,
        ge=0
    ),
    sort_by: SortBy | None = None,
    order: SortOrder = "asc"
):
    return service.list_tasks(
        status=status,
        priority=priority,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        order=order
    )


@router.get(
    "/tasks/count",
    response_model=TaskCountResponse
)
def get_tasks_count(
    service: TaskServiceDep
):
    return { "total": service.get_tasks_count() }


@router.get(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
def get_task(
    task_id: UUID,
    service: TaskServiceDep
):
    return service.get_task(task_id)


@router.put(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
def replace_task(
    service: TaskServiceDep,
    task_id: UUID,
    replacement: TaskReplace
):
    return service.replace_task(
        task_id,
        replacement
    )


@router.patch(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
def update_task(
    service: TaskServiceDep,
    task_id: UUID,
    task_update: TaskUpdate
):
    return service.update_task(
        task_id,
        task_update
    )


@router.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse
)
def update_task_status(
    service: TaskServiceDep,
    task_id: UUID,
    status_update: TaskStatusUpdate
):
    return service.update_task_status(
        task_id,
        status_update.status
    )


@router.delete(
    "/tasks/{task_id}",
    status_code=204
)
def delete_task(
    service: TaskServiceDep,
    task_id: UUID
):
    service.delete_task(task_id)
    return Response(status_code=204)

# 重试任务 为什么使用POST, 而不是PATCH 因为retry是一个具有明确业务语义的操作, 并且每次成功重试会增加计数
@router.post(
    "/tasks/{task_id}/retry",
    status_code=200,
    response_model=TaskResponse
)
def retry_task(
    task_id: UUID,
    service: TaskServiceDep
):
    return service.retry_task(task_id)



