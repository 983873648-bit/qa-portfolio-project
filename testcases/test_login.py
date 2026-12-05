"""登录模块测试：正常/异常/边界，session 级 token 复用。"""
import allure
import pytest

from common.assertions import assert_contains, assert_field, assert_status
from common.extract import get_by_path
from common.extract_store import write_var
from common.http_client import HttpClient
from common.yaml_loader import load_yaml

CASES = load_yaml("data/login.yaml")


@allure.feature("登录模块")
@allure.severity(allure.severity_level.CRITICAL)
class TestLogin:

    @allure.story("用户登录")
    @allure.title("{case[case_name]}")
    @pytest.mark.login
    @pytest.mark.parametrize("case", CASES)
    def test_login(self, case):
        resp = HttpClient().request(
            case["method"], case["path"], json=case.get("json")
        )
        assert_status(resp, case["expect_status"])

        if "expect_field" in case:
            assert_field(resp, case["expect_field"]["expression"],
                         case["expect_field"]["value"])
        if "expect_contains" in case:
            assert_contains(resp, case["expect_contains"])

        if "extract" in case:
            for key, expression in case["extract"].items():
                value = get_by_path(resp.json(), expression)
                assert value is not None, f"未能提取字段: {key}"
                write_var(key, value)

    @allure.story("登录态复用")
    @allure.title("session fixture 全局复用 token")
    @pytest.mark.smoke
    def test_token_reuse(self, token):
        """验证 session fixture 只登录一次且 token 可用。"""
        assert token and len(token) > 20, "token 无效"
        resp = HttpClient(token=token).request("GET", "/auth/me")
        assert_status(resp, 200)
        assert_field(resp, "$.username", "emilys")
