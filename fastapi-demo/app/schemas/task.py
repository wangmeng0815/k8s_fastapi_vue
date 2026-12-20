
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.core.constants import TaskStatus

def clean_title(title: object) -> str:
    if not isinstance(title, str):
        raise ValueError("Title must be a string")

    cleaned_title = title.strip()

    if not cleaned_title:
        raise ValueError("Title cannot be empty")

    return cleaned_title


class TaskCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=100
    )

    description: str = Field(
        default="",
        max_length=500
    )

    priority: int = Field(
        default=3,
        ge=1,
        le=5
    )

    tags: list[str] = Field(
        default_factory=list,
        max_length=5
    )

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, title):
        return clean_title(title)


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

        return clean_title(title)


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: str
    priority: int
    tags: list[str]
    status: TaskStatus
    retry_count: int = Field(
        ge=0
    )


class TaskStatsResponse(BaseModel):
    total: int
    pending: int
    running: int
    completed: int
    failed: int
    cancelled: int


class TaskCountResponse(BaseModel):
    total: int