
from uuid import UUID


class TaskRepository:

    def __init__(self):
        self._tasks: dict[UUID, dict] = {}

    def save(self, task: dict) -> dict:
        task_id = task["id"]

        self._tasks[task_id] = task

        return task

    def find_by_id(
        self,
        task_id: UUID
    ) -> dict | None:
        return self._tasks.get(task_id)

    def find_all(self) -> list[dict]:
        return list(self._tasks.values())

    def delete(self, task_id: UUID) -> bool:
        deleted_task = self._tasks.pop(
            task_id,
            None
        )

        return deleted_task is not None
