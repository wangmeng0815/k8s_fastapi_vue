def resource_generator():
    print("第一步：初始化")

    yield "测试资源"

    print("第三步：清理")


generator = resource_generator()

resource = next(generator)

print("第二步：使用", resource)

next(generator, None)