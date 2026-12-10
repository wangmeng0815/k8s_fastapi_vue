from typing import Literal


TaskStatus = Literal[
    "pending",
    "running",
    "completed",
    "failed",
    "cancelled"
]

SortBy = Literal["priority"]

SortOrder = Literal["asc", "desc"]

ALLOWED_TRANSITIONS: dict[
    TaskStatus,
    set[TaskStatus]
] = {
    "pending": {"running", "cancelled"},
    "running": {
        "completed",
        "failed",
        "cancelled"
    },
    "completed": set(),
    "failed": {"pending"},
    "cancelled": set()
}