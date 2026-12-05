"""接口间参数关联：变量池读写。"""
import os

import yaml

from conf.config import EXTRACT_FILE


def write_var(key: str, value):
    os.makedirs(os.path.dirname(EXTRACT_FILE), exist_ok=True)
    try:
        with open(EXTRACT_FILE, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except FileNotFoundError:
        data = {}
    data[key] = value
    with open(EXTRACT_FILE, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)


def read_var(key: str):
    try:
        with open(EXTRACT_FILE, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        return data.get(key)
    except FileNotFoundError:
        return None


def reset():
    """清空变量池（每次运行前调用，避免残留数据）。"""
    write_var("_reset", None)
    with open(EXTRACT_FILE, "w", encoding="utf-8") as f:
        f.write("{}\n")


def render(text: str) -> str:
    """把 {变量名} 替换为变量池中的值。"""
    if not isinstance(text, str):
        return text
    for key in ("token", "product_id", "cart_id", "user_id"):
        value = read_var(key)
        if value is not None:
            text = text.replace("{" + key + "}", str(value))
    return text
