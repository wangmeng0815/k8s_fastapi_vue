# part1 
from pydantic import BaseModel


class TaskUpdate(BaseModel):
    title: str | None = None
    priority: int | None = None


task_update = TaskUpdate(priority=5)

print(task_update.title)
print(task_update.priority)
print(task_update.model_fields_set)
print(task_update.model_dump())
print(task_update.model_dump(exclude_unset=True))


# part2
print("#################### part2 ####################")
missing_title = TaskUpdate()
explicit_null = TaskUpdate(title=None)

assert missing_title.title is None
assert explicit_null.title is None

assert missing_title.model_fields_set == set()
assert explicit_null.model_fields_set == {"title"}

assert missing_title.model_dump(
    exclude_unset=True
) == {}

assert explicit_null.model_dump(
    exclude_unset=True
) == {"title": None}

print("All assertions passed")

#part3 
print("#################### part3 ####################")
task = {
    "title": "Learn Python",
    "priority": 5,
    "status": "pending"
}

for field_name, field_value in task.items():
    print(field_name, field_value)

removed_priority = task.pop("priority", None)

assert removed_priority == 5
assert "priority" not in task

del task["status"]

assert "status" not in task

print(task)
