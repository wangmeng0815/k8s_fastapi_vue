import logging

from uuid import UUID, uuid4

from app.core.config import settings

from app.core.constants import (
    ALLOWED_TRANSITIONS,
    TaskStatus,
    SortBy,
    SortOrder
)

from app.core.exceptions import (
    TaskNotFoundError,
    TaskConflictError,
    TaskValidationError
)

from app.repositories.task_repository import (
    TaskRepository
)

from app.schemas.task import (
    TaskCreate,
    TaskReplace,
    TaskUpdate,
)

logger = logging.getLogger(__name__)

class TaskService:

    def __init__(
        self,
        repository: TaskRepository
    ):
        self.repository = repository

    # 查询单个任务
    def get_task(self, task_id: UUID) -> dict:
        existing_task = self.repository.find_by_id(
            task_id
        )

        if existing_task is None:
            raise TaskNotFoundError(
                "Task not found"
            )

        return existing_task

    # 检查任务是否允许编辑
    def _ensure_task_editable(
        self,
        task: dict
    ) -> None:
        if task["status"] == "completed":
            raise TaskConflictError(
                "Completed task cannot be edited"
            )

    # 创建任务
    def create_task(
        self,
        task: TaskCreate
    ) -> dict:
        new_task = {
            "id": uuid4(),
            **task.model_dump(),
            "status": "pending",
            "retry_count": 0
        }

        saved_task = self.repository.save(new_task)

        logger.info(
            "Task created: task_id=%s",
            saved_task["id"]
        )

        return saved_task

    # 查询、筛选、排序和分页
    def list_tasks(
        self,
        status: TaskStatus | None = None,
        priority: int | None = None,
        limit: int = 10,
        offset: int = 0,
        sort_by: SortBy | None = None,
        order: SortOrder = "asc"
    ) -> list[dict]:
        all_tasks = self.repository.find_all()

        filtered_tasks = all_tasks

        if status is not None:
            filtered_tasks = [
                task
                for task in filtered_tasks
                if task["status"] == status
            ]

        if priority is not None:
            filtered_tasks = [
                task
                for task in filtered_tasks
                if task["priority"] == priority
            ]

        sorted_tasks = filtered_tasks

        if sort_by == "priority":
            sorted_tasks = sorted(
                filtered_tasks,
                key=lambda task: task["priority"],
                reverse=(order == "desc")
            )

        paginated_tasks = sorted_tasks[
            offset:offset + limit
        ]

        return paginated_tasks

    # PUT 完整更新
    def replace_task(
        self,
        task_id: UUID,
        replacement: TaskReplace
    ) -> dict:
        existing_task = self.get_task(task_id)

        self._ensure_task_editable(existing_task)

        replaced_task = {
            "id": task_id,
            **replacement.model_dump(),
            "status": existing_task["status"],
            "retry_count": existing_task["retry_count"]
        }

        return self.repository.save(replaced_task)

    # PATCH 局部更新
    def update_task(
        self,
        task_id: UUID,
        task_update: TaskUpdate
    ) -> dict:
        existing_task = self.get_task(task_id)

        self._ensure_task_editable(existing_task)

        update_data = task_update.model_dump(
            exclude_unset=True
        )

        for field_name, field_value in update_data.items():
            if field_value is None:
                raise TaskValidationError(
                    f"{field_name} cannot be null"
                )

        updated_task = {
            **existing_task,
            **update_data
        }

        return self.repository.save(updated_task)

    # 更新任务状态
    def update_task_status(
        self,
        task_id: UUID,
        target_status: TaskStatus
    ) -> dict:
        existing_task = self.get_task(task_id)

        current_status = existing_task["status"]

        if current_status == target_status:
            return existing_task

        # failed -> pending 统一走重试逻辑
        if (
            current_status == "failed"
            and target_status == "pending"
        ):
            return self.retry_task(task_id)

        allowed_statuses = ALLOWED_TRANSITIONS[
            current_status
        ]

        if target_status not in allowed_statuses:
            raise TaskConflictError(
                f"Cannot change status from "
                f"{current_status} to {target_status}"
            )

        updated_task = {
            **existing_task,
            "status": target_status
        }

        saved_task = self.repository.save(updated_task)

        logger.info(
            "Task status changed: task_id=%s, from=%s, to=%s",
            task_id,
            current_status,
            target_status
        )

        return saved_task


    # 删除任务
    def delete_task(self, task_id: UUID) -> None:
        existing_task = self.get_task(task_id)

        if existing_task["status"] == "running":
            raise TaskConflictError(
                "Cannot delete a running task"
            )

        self.repository.delete(task_id)

    # 统计任务数量
    def get_tasks_count(self) -> int:
        return len(self.repository.find_all())

    # 统计任务
    def get_stats(self) -> dict:
        all_tasks = self.repository.find_all()

        status_counts = {
            "pending": 0,
            "running": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0
        }

        for task in all_tasks:
            task_status = task["status"]
            status_counts[task_status] += 1

        return {
            "total": len(all_tasks),
            **status_counts
        }

    
    # 重试任务
    def retry_task(self, task_id: UUID) -> dict: 
        existing_task = self.get_task(task_id)

        if existing_task["status"] != "failed":
            raise TaskConflictError(
                "Only failed tasks can be retried"
            )

        if existing_task["retry_count"] >= settings.max_retry_count:
            raise TaskConflictError(
                "Task has reached the maximum retry limit"
            )   

        retried_task = {
            **existing_task,
            "retry_count": existing_task["retry_count"] + 1,
            "status": "pending"
        }

        saved_task = self.repository.save(retried_task);

        logger.info(
            "Task retried: task_id=%s, retry_count=%s",
            task_id,
            saved_task["retry_count"]
        )

        return saved_task
