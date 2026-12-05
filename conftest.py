"""pytest 全局钩子与 fixture。"""
import pytest

from common import db_client, extract_store
from common.extract import get_by_path
from common.http_client import HttpClient
from conf.config import LOGIN_PASSWORD, LOGIN_USERNAME


def pytest_configure(config):
    """每次运行前清空变量池和影子库，保证用例独立。"""
    extract_store.reset()
    db_client.reset()


@pytest.fixture(scope="session")
def token():
    """session 级：整个测试会话只登录一次，token 全用例复用（范本的职责3）。"""
    resp = HttpClient().request(
        "POST", "/auth/login",
        json={"username": LOGIN_USERNAME, "password": LOGIN_PASSWORD},
    )
    assert resp.status_code == 200, f"登录失败: {resp.text}"
    value = get_by_path(resp.json(), "$..accessToken")
    assert value, "未获取到 accessToken"
    extract_store.write_var("token", value)
    return value


@pytest.fixture(scope="session")
def api(token):
    """带 token 的 HttpClient，供需要鉴权的用例使用。"""
    return HttpClient(token=token)
