# -*- coding: utf-8 -*-
"""
阶段1 一键探测脚本：帮你"看到"接口真实的返回长什么样。

怎么用（照着敲就行）：
1. 打开命令行，进入项目目录：
   cd D:/workbuddy/2026-12-03-13-28-35/qa-portfolio-project
2. 运行：
   python step1_probe.py
3. 如果提示 "No module named requests"，先运行：
   pip install requests

看不懂代码没关系，你只要看每次打印出来的「状态码」和「返回」。
"""
import json
import requests

BASE = "https://dummyjson.com"


def probe(title, method, path, **kwargs):
    """发一个请求，并把状态码和返回内容打印出来。"""
    print("\n" + "=" * 64)
    print("【" + title + "】")
    print("请求：" + method + " " + BASE + path)
    try:
        resp = requests.request(method, BASE + path, timeout=20, **kwargs)
        print("状态码：" + str(resp.status_code))
        try:
            print("返回（节选）：" + json.dumps(resp.json(), ensure_ascii=False)[:300])
        except ValueError:
            print("返回（文本）：" + resp.text[:300])
        return resp
    except Exception as exc:
        print("请求失败：" + type(exc).__name__ + " " + str(exc)[:100])
        return None


def main():
    print("开始探测 DummyJSON 靶场：6 个接口 + 常见异常/边界场景")

    # ---------- 1. 登录 ----------
    login_resp = probe(
        "1 登录 - 正常（正确账号密码）", "POST", "/auth/login",
        json={"username": "emilys", "password": "emilyspass"},
    )
    token = ""
    if login_resp is not None:
        token = login_resp.json().get("accessToken", "")

    probe(
        "1 登录 - 异常（密码输错）", "POST", "/auth/login",
        json={"username": "emilys", "password": "wrongpass"},
    )
    probe(
        "1 登录 - 边界（用户名留空）", "POST", "/auth/login",
        json={"username": "", "password": "emilyspass"},
    )

    # ---------- 2. 当前用户 ----------
    if token:
        probe(
            "2 当前用户 - 正常（带有效 token）", "GET", "/auth/me",
            headers={"Authorization": "Bearer " + token},
        )
    probe("2 当前用户 - 异常（不带 token）", "GET", "/auth/me")

    # ---------- 3. 商品列表 ----------
    probe("3 商品列表 - 正常（limit=5）", "GET", "/products", params={"limit": 5})
    probe("3 商品列表 - 边界（limit=1）", "GET", "/products", params={"limit": 1})

    # ---------- 4. 商品详情 ----------
    probe("4 商品详情 - 正常（id=1）", "GET", "/products/1")
    probe("4 商品详情 - 异常（id 不存在）", "GET", "/products/99999")

    # ---------- 5. 购物车 ----------
    probe(
        "5 购物车 - 正常（加购 1 件商品）", "POST", "/carts/add",
        json={"userId": 1, "products": [{"id": 1, "quantity": 2}]},
    )
    probe(
        "5 购物车 - 边界（空商品列表）", "POST", "/carts/add",
        json={"userId": 1, "products": []},
    )

    # ---------- 6. 用户列表 ----------
    probe("6 用户列表 - 正常（limit=5）", "GET", "/users", params={"limit": 5})
    probe("6 用户详情 - 正常（id=1）", "GET", "/users/1")

    print("\n" + "=" * 64)
    print("探测完成。你现在已经知道每个接口正常/异常/边界返回什么了。")


if __name__ == "__main__":
    main()
