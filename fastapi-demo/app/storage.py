import json
import os
from pathlib import Path


def get_data_file() -> Path:
    data_dir = Path(
        os.getenv("DATA_DIR", "./data")
    )

    return data_dir / "tasks.json"


def load_tasks() -> list[dict]:
    data_file = get_data_file()

    if not data_file.exists():
        return []

    with data_file.open(
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def save_tasks(tasks: list[dict]) -> None:
    data_file = get_data_file()

    data_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with data_file.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            tasks,
            file,
            ensure_ascii=False,
            indent=4
        )