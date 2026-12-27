from typing import Annotated
from fastapi import Depends

from app.repositories.json_task_repository import (
    JsonTaskRepository
)

from app.services.task_service import TaskService

repository = JsonTaskRepository()

# Service实例
task_service = TaskService(repository)

# 提供Service的函数
def get_task_service() -> TaskService: 
    return task_service

# 可以把 Annotated 理解为：在原本的类型注解上附加额外信息，供 FastAPI 等框架读取。
# 它并不是 TypeScript 的普通类型别名，也不是单纯的运行时装饰器。
# 包含依赖注入信息的类型注解
TaskServiceDep = Annotated[
    TaskService,
    Depends(get_task_service)
]