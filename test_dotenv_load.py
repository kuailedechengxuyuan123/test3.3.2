import os
import pytest
from dotenv import load_dotenv


# --- 更可靠的环境隔离 Fixture ---
@pytest.fixture
def clean_env():
    """
    测试前记录当前环境变量的快照，测试后清理新增的变量。
    """
    # 1. 记录测试开始前所有已存在的环境变量键
    original_env_keys = set(os.environ.keys())

    # 2. 执行测试用例
    yield

    # 3. 测试结束后，删除所有在测试期间新增的环境变量
    current_env_keys = set(os.environ.keys())
    new_keys = current_env_keys - original_env_keys
    for key in new_keys:
        del os.environ[key]


# --- 你的其他 Fixture 和测试用例 ---
@pytest.fixture(scope="function")
def env_file(tmp_path):
    env_content = """
# 注释行（应被忽略）
DEBUG=True
DATABASE_URL=postgresql://user:pass@localhost:5432/db
API_KEY=1234567890
EMPTY_VAR=
    """
    env_path = tmp_path / ".env"
    env_path.write_text(env_content.strip(), encoding="utf-8")
    return env_path


@pytest.fixture(scope="function")
def prod_env_file(tmp_path):
    prod_env_content = """
DEBUG=False
DATABASE_URL=postgresql://user:pass@prod-host:5432/prod-db
    """
    prod_path = tmp_path / ".env.prod"
    prod_path.write_text(prod_env_content.strip(), encoding="utf-8")
    return prod_path


# --- 在每个测试用例中使用 clean_env fixture ---
def test_load_default_env(env_file, clean_env):
    result = load_dotenv(dotenv_path=env_file)
    assert result is True
    assert os.getenv("DEBUG") == "True"
    assert os.getenv("DATABASE_URL") == "postgresql://user:pass@localhost:5432/db"
    assert os.getenv("API_KEY") == "1234567890"
    assert os.getenv("EMPTY_VAR") == ""


def test_load_nonexistent_env(tmp_path, clean_env):
    non_existent_path = tmp_path / "nonexistent.env"
    result = load_dotenv(dotenv_path=non_existent_path)
    assert result is False
    assert os.getenv("DEBUG") is None


def test_load_custom_env(prod_env_file, env_file, clean_env):
    load_dotenv(dotenv_path=env_file)
    assert os.getenv("DEBUG") == "True"

    result = load_dotenv(dotenv_path=prod_env_file, override=True)
    assert result is True
    assert os.getenv("DEBUG") == "False"
    assert os.getenv("DATABASE_URL") == "postgresql://user:pass@prod-host:5432/prod-db"
    assert os.getenv("API_KEY") == "1234567890"