import pytest

# pytest 内置 Fixture：monkeypatch，临时修改环境变量、对象属性等，并在测试结束后自动撤销修改

from pydantic import ValidationError

from app.core.config import Settings


def test_environment_config(monkeypatch):
    # 临时设置环境变量
    monkeypatch.setenv(
        "APP_ENV",
        "testing"
    )

    monkeypatch.setenv(
        "MAX_PAGE_SIZE",
        "50"
    )

    # 创建新的配置实例，不读取 .env
    test_settings = Settings(
        _env_file=None
    )

    # 验证配置读取结果
    assert test_settings.app_env == "testing"

    assert test_settings.max_page_size == 50


def test_invalid_environment_config(monkeypatch):
    # 设置不合法的环境变量
    monkeypatch.setenv(
        "MAX_PAGE_SIZE",
        "0"
    )

    # 验证配置校验失败
    with pytest.raises(ValidationError):
        Settings(_env_file=None)

    # 对比ts
    # raises 对比 ts
    # expect(() => {
    #     Settings(_env_file=None)
    # }).toThrow(ValidationError);


# 测试无效的重试次数配置
@pytest.mark.parametrize(
    "invalid_retry_count",
    ["-1", "11", "abc"]
)
def test_invalid_retry_count_config(
    monkeypatch,
    invalid_retry_count
):
    monkeypatch.setenv(
        "MAX_RETRY_COUNT",
        invalid_retry_count
    )

    with pytest.raises(ValidationError):
        Settings(_env_file=None)