from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

# 1. 定义嵌套模型
class Address(BaseModel):
    city: str
    street: str

class User(BaseModel):
    id: int
    name: str = Field(alias="userName")          # 别名，用于演示 by_alias
    email: Optional[str] = None
    created_at: datetime
    address: Address                              # 嵌套模型
    tags: list[str] = []

# 2. 构造实例
user = User(
    id=1,
    userName="alice",                             # 用别名传参
    created_at=datetime(2026, 11, 26, 10, 30, 0),
    address=Address(city="Beijing", street="Main St"),
    tags=["admin", "dev"],
)

print("=" * 60)
print("1. model_dump() 默认行为")
print("=" * 60)
d1 = user.model_dump()
print(type(d1))                # <class 'dict'>
print(d1)
print("created_at 类型:", type(d1["created_at"]))   # 仍是 datetime 对象

print("\n" + "=" * 60)
print("2. model_dump(mode='json') —— 值变成 JSON 兼容类型")
print("=" * 60)
d2 = user.model_dump(mode="json")
print(d2)
print("created_at 类型:", type(d2["created_at"]))   # 变成 str

print("\n" + "=" * 60)
print("3. model_dump(by_alias=True) —— 使用字段别名")
print("=" * 60)
d3 = user.model_dump(by_alias=True)
print(d3)                       # 键变成 "userName"

print("\n" + "=" * 60)
print("4. model_dump(exclude={...}, exclude_none=True)")
print("=" * 60)
d4 = user.model_dump(exclude={"address", "tags"}, exclude_none=True)
print(d4)                       # 不含 address/tags，且 email 为 None 被排除

print("\n" + "=" * 60)
print("5. model_dump_json() —— 直接得到 JSON 字符串")
print("=" * 60)
j1 = user.model_dump_json()
print(type(j1))                 # <class 'str'>
print(j1)                       # datetime 自动序列化为 ISO 字符串

print("\n" + "=" * 60)
print("6. model_dump_json(indent=2, by_alias=True)")
print("=" * 60)
j2 = user.model_dump_json(indent=2, by_alias=True)
print(j2)

print("\n" + "=" * 60)
print("7. 对比：dict(user) 不会递归转换嵌套模型")
print("=" * 60)
d_builtin = dict(user)
print(d_builtin)
print("address 类型:", type(d_builtin["address"]))   # 仍是 Address 对象，不是 dict