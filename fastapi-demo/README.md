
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