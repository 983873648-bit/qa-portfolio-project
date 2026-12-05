"""购物车模块测试：业务链路 + 参数关联 + 双校验。"""
import allure
import pytest

from common import db_client
from common.assertions import (assert_contains, assert_field, assert_schema,
                               assert_status)
from common.extract import get_by_path
from common.extract_store import write_var
from common.http_client import HttpClient
from common.yaml_loader import load_yaml

CASES = load_yaml("data/cart.yaml")
SCHEMAS = load_yaml("data/schemas.yaml")


@allure.feature("购物车模块")
class TestCart:

    @allure.story("购物车操作")
    @allure.title("{case[case_name]}")
    @pytest.mark.cart
    @pytest.mark.parametrize("case", CASES)
    def test_cart(self, case):
        resp = HttpClient().request(
            case["method"], case["path"], json=case.get("json")
        )
        assert_status(resp, case["expect_status"])

        if "expect_field" in case:
            assert_field(resp, case["expect_field"]["expression"],
                         case["expect_field"]["value"])
        if "expect_contains" in case:
            assert_contains(resp, case["expect_contains"])
        if "schema" in case:
            assert_schema(resp.json(), SCHEMAS[case["schema"]])

        if "extract" in case:
            for key, expression in case["extract"].items():
                value = get_by_path(resp.json(), expression)
                assert value is not None, f"未能提取字段: {key}"
                write_var(key, value)

        if "db_check" in case:
            field_value = get_by_path(resp.json(), case["db_check"]["expression"])
            assert field_value is not None
            db_client.save_snapshot(
                case["case_name"], case["path"],
                case["db_check"]["entity_id"],
                case["db_check"]["field_name"], field_value,
            )
            row = db_client.query_one(
                "SELECT field_value FROM api_snapshots WHERE case_name=?",
                (case["case_name"],),
            )
            assert row and str(row[0]) == str(field_value), "数据库校验失败"
