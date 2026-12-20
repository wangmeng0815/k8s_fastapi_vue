import os

debug = os.getenv("DEBUG", "false")
max_retries = os.getenv("MAX_RETRIES", "3")

print("===== DEBUG =====")

print("原始值:", repr(debug))
print("原始类型:", type(debug).__name__)
print("bool转换:", bool(debug))
print("正确转换:", debug == "true")

print("===== MAX_RETRIES =====")

print("原始值:", repr(max_retries))
print("原始类型:", type(max_retries).__name__)
print("bool转换:", bool(max_retries))
print("int转换:", int(max_retries))