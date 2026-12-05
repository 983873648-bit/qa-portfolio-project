"""全局配置：多环境切换 + 靶场地址 + 变量池/数据库/日志路径。

切换环境只需改 ENV 一个值（或通过环境变量 QA_ENV 覆盖）。
"""
import os

ENV = os.getenv("QA_ENV", "test").lower()

CONFIG = {
    "dev": {
        "base_url": "https://dummyjson.com",
        "timeout": 10,
    },
    "test": {
        "base_url": "https://dummyjson.com",
        "timeout": 10,
    },
}

BASE_URL = CONFIG[ENV]["base_url"]
TIMEOUT = CONFIG[ENV]["timeout"]

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACT_FILE = os.path.join(PROJECT_ROOT, "data", "extract.yaml")
DB_PATH = os.path.join(PROJECT_ROOT, "data", "shadow.db")
LOG_FILE = os.path.join(PROJECT_ROOT, "logs", "run.log")

# 公开测试账号（DummyJSON 官方示例账号，非敏感信息）
LOGIN_USERNAME = "emilys"
LOGIN_PASSWORD = "emilyspass"
