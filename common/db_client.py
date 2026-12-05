"""数据库校验模块：本地 SQLite 影子库。

设计说明：
  DummyJSON 是公开靶场，无法访问其服务端数据库。
  因此把接口返回的关键业务数据落到本地 SQLite 影子库，再用 SQL 断言，
  从而真实演示「接口响应 + 数据库落库」双重校验的完整机制。
  在真实企业项目中，只需把 connect() 换成 PyMySQL 连接生产/测试库即可，
  上层 query_one / save_snapshot 的调用方式不变。
"""
import os
import sqlite3

from conf.config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS api_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_name TEXT NOT NULL,
    api_name TEXT NOT NULL,
    entity_id INTEGER,
    field_name TEXT,
    field_value TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(SCHEMA)
    return conn


def save_snapshot(case_name, api_name, entity_id, field_name, field_value):
    """把接口返回的关键字段写入影子库（模拟落库）。"""
    conn = connect()
    try:
        conn.execute(
            "INSERT INTO api_snapshots "
            "(case_name, api_name, entity_id, field_name, field_value) "
            "VALUES (?, ?, ?, ?, ?)",
            (case_name, api_name, entity_id, field_name, str(field_value)),
        )
        conn.commit()
    finally:
        conn.close()


def query_one(sql: str, params=()):
    """参数化查询，返回第一条结果（防 SQL 注入）。"""
    conn = connect()
    try:
        cur = conn.execute(sql, params)
        return cur.fetchone()
    finally:
        conn.close()


def reset():
    """清空影子库，保证每次运行独立。"""
    conn = connect()
    try:
        conn.execute("DELETE FROM api_snapshots")
        conn.commit()
    finally:
        conn.close()
