"""YAML 数据加载器。"""
import os

import yaml


def load_yaml(relative_path: str):
    """relative_path 相对项目根目录，例如 data/login.yaml。"""
    from conf.config import PROJECT_ROOT
    path = os.path.join(PROJECT_ROOT, relative_path)
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def dump_yaml(path: str, data):
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
