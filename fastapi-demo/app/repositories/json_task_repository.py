import json
import os

from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock
from uuid import UUID

from app.repositories.task_repository import (
    TaskRepository
)

from app.schemas.task import TaskResponse


class JsonTaskRepository(TaskRepository):

    def __init__(
        self,
        data_file: Path | None = None
    ):
        super().__init__()

        if data_file is None:
            data_dir = Path(
                os.getenv("DATA_DIR", "./data")
            )

            data_file = data_dir / "tasks.json"

        self._data_file = data_file

        self._lock = Lock()

        self._tasks = self._load_tasks()

    def _load_tasks(self) -> dict[UUID, dict]:
        if not self._data_file.exists():
            return {}

        with self._data_file.open(
            "r",
            encoding="utf-8"
        ) as file:
            raw_tasks = json.load(file)

        if not isinstance(raw_tasks, list):
            raise ValueError(
                "tasks.json must contain a list"
            )

        tasks: dict[UUID, dict] = {}

        for raw_task in raw_tasks:
            task = TaskResponse.model_validate(
                raw_task
            ).model_dump()

            tasks[task["id"]] = task

        return tasks

    def _save_tasks(
        self,
        tasks: dict[UUID, dict]
    ) -> None:
        self._data_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        serializable_tasks = [
            TaskResponse.model_validate(
                task
            ).model_dump(mode="json")
            for task in tasks.values()
        ]

        temp_path: Path | None = None

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._data_file.parent,
                prefix=".tasks-",
                suffix=".tmp",
                delete=False
            ) as temp_file:
                temp_path = Path(temp_file.name)

                json.dump(
                    serializable_tasks,
                    temp_file,
                    ensure_ascii=False,
                    indent=4
                )

                temp_file.flush()

                os.fsync(temp_file.fileno())

            os.replace(
                temp_path,
                self._data_file
            )

        finally:
            if temp_path is not None:
                temp_path.unlink(
                    missing_ok=True
                )

    def save(
        self,
        task: dict
    ) -> dict:
        validated_task = TaskResponse.model_validate(
            task
        ).model_dump()

        with self._lock:
            task_id = validated_task["id"]

            updated_tasks = self._tasks.copy()

            updated_tasks[task_id] = validated_task

            self._save_tasks(updated_tasks)

            self._tasks = updated_tasks

            return validated_task

    def delete(
        self,
        task_id: UUID
    ) -> bool:
        with self._lock:
            if task_id not in self._tasks:
                return False

            updated_tasks = self._tasks.copy()

            del updated_tasks[task_id]

            self._save_tasks(updated_tasks)

            self._tasks = updated_tasks

            return True