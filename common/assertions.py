"""断言引擎：状态码 / JSON 字段 / 文本包含 / 契约校验（自研轻量实现）。

自研契约校验支持 required / properties（type: object/array/string/integer/number），
不依赖 jsonschema 库，避免第三方依赖冲突，且逻辑可读、面试可讲。
"""
from common.extract import get_by_path

TYPE_MAP = {
    "object": dict,
    "array": list,
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
}


def assert_status(resp, expected: int):
    assert resp.status_code == expected, (
        f"状态码期望 {expected}，实际 {resp.status_code}，响应: {resp.text}"
    )


def assert_field(resp, expression: str, expected):
    result = get_by_path(resp.json(), expression)
    assert result is not None, f"JSON 路径 {expression} 未取到值"
    assert result == expected, f"字段期望 {expected}，实际 {result}"


def assert_contains(resp, text: str):
    assert text in resp.text, f"响应中不包含: {text}"


def _check_type(value, expected_type: str, path: str):
    py_type = TYPE_MAP.get(expected_type)
    if py_type is None:
        return
    assert isinstance(value, py_type), (
        f"契约校验失败: {path} 期望类型 {expected_type}，实际 {type(value).__name__}"
    )


def _validate(instance, schema: dict, path: str = "$"):
    if "type" in schema:
        _check_type(instance, schema["type"], path)
    for key in schema.get("required", []):
        assert isinstance(instance, dict) and key in instance, (
            f"契约校验失败: {path} 缺少必填字段 {key}"
        )
    for key, sub_schema in schema.get("properties", {}).items():
        if isinstance(instance, dict) and key in instance:
            _validate(instance[key], sub_schema, f"{path}.{key}")
    if "items" in schema and isinstance(instance, list):
        for idx, item in enumerate(instance):
            _validate(item, schema["items"], f"{path}[{idx}]")


def assert_schema(instance, schema: dict):
    """自研契约校验：验证响应结构符合 schema 定义。"""
    _validate(instance, schema)
