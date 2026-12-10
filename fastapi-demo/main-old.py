# def main():
#     print("Hello from fastapi-demo!")


# if __name__ == "__main__":
#     main()
from uuid import UUID, uuid4
from fastapi import FastAPI, HTTPException, Query, Path, Body, Response
from pydantic import BaseModel, Field, field_validator
from typing import Literal

app = FastAPI(title="Agent Task API")

# =========================
# 类型定义
# =========================
TaskStatus = Literal[
    "pending",
    "running",
    "completed",
    "cancelled",
    "failed"
]

ALLOWED_TRANSITIONS: dict[
    TaskStatus,
    set[TaskStatus]
] = {
    "pending": {"running", "cancelled"},
    "running": {"completed", "failed", "cancelled"},
    "completed": set(),
    "cancelled": set(),
    "failed": {"pending"}
}

# =========================
# 请求模型
# =========================
class TaskCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=100,
        description="任务标题"
    )

    description: str = Field(
        default="",
        max_length=500,
        description="任务描述"
    )

    priority: int = Field(
        default=3,
        ge=1,
        le=5,
        description="任务优先级"
    )

    tags: list[str] = Field(
        default = [],
        description="任务标签",
        max_length=5
    )

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, title: str) -> str:
        if not isinstance(title, str):
            raise ValueError("Title must be a string")

        cleaned_title = title.strip()

        if not cleaned_title:
            raise ValueError("Title cannot be empty")

        return cleaned_title

class TaskReplace(TaskCreate):
    pass

class TaskUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=500
    )

    priority: int | None = Field(
        default=None,
        ge=1,
        le=5
    )

    tags: list[str] | None = Field(
        default=None,
        max_length=5
    )

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, title):
        if title is None:
            return None

        if not isinstance(title, str):
            raise ValueError("Title must be a string")

        cleaned_title = title.strip()

        if not cleaned_title:
            raise ValueError("Title cannot be empty")

        return cleaned_title


# =========================
# 响应模型
# =========================
class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: str
    priority: int
    status: TaskStatus
    tags: list[str]


class TaskStatsResponse(BaseModel):
    total_tasks: int
    pending_tasks: int
    running_tasks: int
    completed_tasks: int
    failed_tasks: int

class TaskStatusUpdate(BaseModel):
    status: TaskStatus


# 暂时使用内存保存任务
tasks: dict[UUID, dict] = {}

# =========================
# 公共业务函数
# =========================

def get_existing_task(task_id: UUID) -> dict:
    existing_task = tasks.get(task_id)

    if existing_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return existing_task

def ensure_task_editable(task: dict):
    if task["status"] == "completed":
        raise HTTPException(
            status_code=409,
            detail="Completed task cannot be edited"
        )

# =========================
# API 路由
# =========================
@app.get("/")
def hello():
    return {"message": "Hello FastAPI"}


@app.get("/health")
def health():
    return {"status": "ok"}


# 添加任务
@app.post(
    "/tasks", 
    status_code=201, 
    response_model=TaskResponse
)
def create_task(task: TaskCreate):
    task_id = uuid4()
    new_task = {
        "id": task_id,
        **task.model_dump(),
        "status": "pending",
    }

    tasks[task_id] = new_task
    return new_task

# 获取任务列表
@app.get(
    "/tasks", 
    response_model=list[TaskResponse]
)
def list_tasks(
    status: TaskStatus | None = None,
    offset: int = Query(default=0, ge=0, description="偏移量"),
    limit: int = Query(default=10, ge=1, le=100, description="每页任务数量"),
    priority: int | None = Query(default=None, ge=1, le=5, description="任务优先级"),
    sort_by: Literal["priority"] | None = Query(default=None, description="排序字段"),
    order: Literal["asc", "desc"] = Query(default="asc", description="排序顺序")
):
    all_tasks = list(tasks.values())

    filtered_tasks = all_tasks

    if status is not None:
        filtered_tasks = [
            task
            for task in all_tasks
            if task["status"] == status
        ]

    if priority is not None:
        filtered_tasks = [
            task
            for task in filtered_tasks
            if task["priority"] == priority
        ]

    if sort_by == "priority":
        filtered_tasks = sorted(
            filtered_tasks,
            key=lambda task: task[sort_by],
            reverse=(order == "desc")
        )

    paginated_tasks = filtered_tasks[offset:offset + limit]
    return paginated_tasks


# 获取单个任务
@app.get(
    "/tasks/{task_id}", 
    response_model=TaskResponse
)
def get_task(task_id: UUID = Path(description="任务ID")):
    task = tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

# 更新任务
@app.put(
    "/tasks/{task_id}", 
    response_model=TaskResponse
)
def update_task(
    task_id: UUID = Path(description="任务ID"), 
    replacement: TaskReplace = Body(...)
):
    existing_task = get_existing_task(task_id)
    ensure_task_editable(existing_task)

    replaced_task = {
        "id": task_id,
        **replacement.model_dump(),
        "status": existing_task["status"]
    }
        
    tasks[task_id] = replaced_task;
    return replaced_task

# 更新任务
@app.patch(
    "/tasks/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: UUID,
    task_update: TaskUpdate
):
    existing_task = get_existing_task(task_id)

    ensure_task_editable(existing_task)

    update_data = task_update.model_dump(
        exclude_unset=True
    )

    for field_name, field_value in update_data.items():
        if field_value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field_name} cannot be null"
            )

    updated_task = {
        **existing_task,
        **update_data
    }

    tasks[task_id] = updated_task

    return updated_task

# 更新任务状态
@app.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse
)
def update_task_status(
    task_id: UUID,
    status_update=TaskStatusUpdate
):
    existing_task = get_existing_task(task_id)

    ensure_task_editable(existing_task)

    current_status = existing_task["status"]
    target_status = status_update.status

    if current_status == target_status:
        return existing_task

    allowed_statuses = ALLOWED_TRANSITIONS[
        current_status
    ]

    if target_status not in allowed_statuses:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Cannot change status from "
                f"{current_status} to {target_status}"
            )
        )

    updated_task = {
        **existing_task,
        "status": target_status
    }

    tasks[task_id] = updated_task
    return updated_task


# 删除任务
@app.delete(
    "/tasks/{task_id}",
    status_code=200
)
def delete_task(task_id: UUID):

    existing_task = get_existing_task(task_id)
    if existing_task["status"] == "running":
        raise HTTPException(
            status_code=409,
            detail="Task is running"
        )


    deleted_task = tasks.pop(task_id, None)

    if deleted_task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Deleted successfully"}



# 获取统计信息
@app.get("/stats", response_model=TaskStatsResponse)
def get_stats():
    return {
        "total_tasks": len(tasks),
        "pending_tasks": len([
            task for task in tasks.values()
            if task["status"] == "pending"
        ]),
        "running_tasks": len([
            task for task in tasks.values()
            if task["status"] == "running"
        ]),
        "completed_tasks": len([
            task for task in tasks.values()
            if task["status"] == "completed"
        ]),
        "failed_tasks": len([
            task for task in tasks.values()
            if task["status"] == "failed"
        ]),
    }