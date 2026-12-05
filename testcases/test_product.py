"""商品模块测试：响应断言 + Schema 契约 + 数据库影子落库校验。"""
import allure
import pytest

from common import db_client
from common.assertions import (assert_contains, assert_field, assert_schema,
                               assert_status)
from common.extract import get_by_path
from common.extract_store import write_var
from common.http_client import HttpClient
from common.yaml_loader import load_yaml

CASES = load_yaml("data/product.yaml")
SCHEMAS = load_yaml("data/schemas.yaml")


@allure.feature("商品模块")
class TestProduct:

    @allure.story("商品查询")
    @allure.title("{case[case_name]}")
    @pytest.mark.product
    @pytest.mark.parametrize("case", CASES)
    def test_product(self, case):
        resp = HttpClient().request(
            case["method"], case["path"], params=case.get("params")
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

        # 双重校验：把响应关键字段落到影子库，再用 SQL 断言
        if "db_check" in case:
            field_value = get_by_path(resp.json(), case["db_check"]["expression"])
            assert field_value is not None, "db_check 表达式未取到值"
            db_client.save_snapshot(
                case["case_name"], case["path"],
                case["db_check"]["entity_id"],
                case["db_check"]["field_name"], field_value,
            )
            row = db_client.query_one(
                "SELECT field_value FROM api_snapshots "
                "WHERE case_name=? AND field_name=?",
                (case["case_name"], case["db_check"]["field_name"]),
            )
            assert row is not None, "影子库未写入数据"
            assert str(row[0]) == str(field_value), (
                f"数据库校验失败: 期望 {field_value}，实际 {row[0]}"
            )
