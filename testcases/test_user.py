"""用户模块测试：列表提取 id → 详情按 id 查询（参数关联，模块内自闭环）。"""
import allure
import pytest

from common.assertions import assert_field, assert_status
from common.extract import get_by_path
from common.extract_store import read_var
from common.http_client import HttpClient
from common.yaml_loader import load_yaml

CASES = load_yaml("data/user.yaml")


@allure.feature("用户模块")
class TestUser:

    @allure.story("用户查询")
    @allure.title("{case[case_name]}")
    @pytest.mark.regression
    @pytest.mark.parametrize("case", CASES)
    def test_user(self, case):
        resp = HttpClient().request(
            case["method"], case["path"], params=case.get("params")
        )
        assert_status(resp, case["expect_status"])
        if "expect_field" in case:
            assert_field(resp, case["expect_field"]["expression"],
                         case["expect_field"]["value"])

        if "extract" in case:
            for key, expression in case["extract"].items():
                value = get_by_path(resp.json(), expression)
                assert value is not None
                from common.extract_store import write_var
                write_var(key, value)

    @allure.story("用户查询")
    @allure.title("参数关联：列表提取id后查详情")
    @pytest.mark.regression
    def test_user_chain(self):
        """模块内闭环：先查列表提取 id，再用该 id 查详情。不依赖其他模块。"""
        resp = HttpClient().request("GET", "/users", params={"limit": 3})
        assert_status(resp, 200)
        uid = get_by_path(resp.json(), "$.users[0].id")
        assert uid is not None

        detail = HttpClient().request("GET", f"/users/{uid}")
        assert_status(detail, 200)
        assert_field(detail, "$.id", uid)
