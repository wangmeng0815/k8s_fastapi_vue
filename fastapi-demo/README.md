
# Agent Task API

基于 Python、FastAPI 和 Pydantic 实现的任务管理服务，用于学习 Python 后端工程化、AI Agent 任务管理、Docker 和 Kubernetes。

## 技术栈

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- Pydantic Settings
- uv
- pytest
- HTTPX

## 项目功能

- 任务 CRUD 与 UUID 标识
- 任务筛选、排序、分页
- 任务状态机
- 任务统计与数量查询
- 失败任务重试与最大次数限制
- 全局异常处理
- 分层架构与依赖注入
- 环境变量配置与校验
- 应用日志
- 自动化测试

## 安装依赖

```bash
uv sync --locked
```

## 开发模式

```bash
uv run fastapi dev app/main.py
```

## 本地部署模式

```bash
APP_ENV=production DEBUG=false uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## 自动化测试

```bash
uv run python -m pytest -v
```

## API 文档

- Swagger UI: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

## API 接口

| Method | Path | Description |
|---|---|---|
| GET | /health | 健康检查 |
| POST | /tasks | 创建任务 |
| GET | /tasks | 查询任务列表 |
| GET | /tasks/count | 查询任务数量 |
| GET | /tasks/{task_id} | 查询任务详情 |
| PUT | /tasks/{task_id} | 完整更新任务 |
| PATCH | /tasks/{task_id} | 局部更新任务 |
| PATCH | /tasks/{task_id}/status | 更新任务状态 |
| POST | /tasks/{task_id}/retry | 重试失败任务 |
| DELETE | /tasks/{task_id} | 删除任务 |
| GET | /stats | 任务统计 |

## 环境变量

| Variable | Default | Description |
|---|---|---|
| APP_NAME | Agent Task API | 应用名称 |
| APP_ENV | development | 运行环境 |
| DEBUG | false | 调试模式 |
| MAX_PAGE_SIZE | 100 | 最大分页数量 |
| MAX_RETRY_COUNT | 3 | 最大重试次数 |
| LOG_LEVEL | INFO | 日志等级 |

## 项目架构

Router → Service → Repository

Schema 负责数据校验和响应契约，Core 负责公共配置、异常、常量和日志。

## 当前限制

- 使用进程内存存储，重启后任务数据丢失。
- 多个应用进程之间不会自动共享任务数据。
- 尚未实现数据库持久化、身份认证、并发事务和后台任务队列。
- 任务重试目前只管理业务状态，不会自动执行真实 AI Agent。



```bash
uv init fastapi-demo --python 3.12

uv add "fastapi[standard]"

uv run fastapi dev main.py
或
uv run uvicorn main:app --reload
```

```
或 
创建 .env文件
UVICORN_PORT=8080
UVICORN_HOST=0.0.0.0

创建 Makefile 
.PHONY: dev

dev:
	uv run --env-file .env uvicorn main:app --reload

执行 
make dev

```


```
PYTHONPATH=. uv run python learn/learn_repositories.py
```