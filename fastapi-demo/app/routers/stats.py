from fastapi import APIRouter
# from app.services.task_service import TaskService
from app.dependencies import TaskServiceDep
from app.schemas.task import TaskStatsResponse

# from app.repositories.task_repository import (
#     TaskRepository
# )

router = APIRouter(tags=["Stats"])

# repository = TaskRepository()
# task_service = TaskService(repository);

@router.get(
    "/stats",
    response_model=TaskStatsResponse
)
def get_stats(
    service: TaskServiceDep
):
    return service.get_stats()