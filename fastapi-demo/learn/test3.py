allowed_statuses = {
    "running",
    "cancelled",
    "running"
}

print(len(allowed_statuses))

print("running" in allowed_statuses)
print("completed" in allowed_statuses)

allowed_statuses.add("failed")
allowed_statuses.discard("cancelled")

print(allowed_statuses)