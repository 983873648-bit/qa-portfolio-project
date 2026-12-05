#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
零依赖 Allure 报告查看器
------------------------------------------------
作用：读取 reports/allure-results 里 pytest 生成的 .json 结果，
      拼成一个网页报告 reports/report.html，并用默认浏览器打开。

为什么需要它：
    allure-pytest 只负责"生成数据"，要打开网页版报告还得另装 allure 命令行工具。
    本脚本用 Python 标准库直接读数据生成网页，无需额外安装任何东西。

用法（在项目根目录执行）：
    python view_report.py
"""
import json
import glob
import os
import webbrowser
from datetime import datetime
from html import escape

BASE = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(BASE, "reports", "allure-results")
OUTPUT = os.path.join(BASE, "reports", "report.html")

STATUS_TEXT = {
    "passed": "通过",
    "failed": "失败",
    "broken": "异常",
    "skipped": "跳过",
    "unknown": "未知",
}


def load_cases():
    """读取所有 result.json；同一用例多次运行只保留最新一次。"""
    files = glob.glob(os.path.join(RESULTS_DIR, "*-result.json"))
    latest = {}
    for path in files:
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue
        key = (data.get("fullName", ""), data.get("name", ""))
        start = data.get("start", 0) or 0
        if key not in latest or start > latest[key]["start"]:
            labels = {x.get("name"): x.get("value") for x in data.get("labels", [])}
            stop = data.get("stop", 0) or 0
            latest[key] = {
                "name": data.get("name", "(未命名用例)"),
                "status": data.get("status", "unknown"),
                "feature": labels.get("feature", "未分类"),
                "story": labels.get("story", ""),
                "tag": labels.get("tag", ""),
                "start": start,
                "duration_ms": max(0, stop - start),
                "parameters": data.get("parameters", []),
            }
    return sorted(latest.values(), key=lambda x: (x["feature"], x["name"]))


def fmt_time(ms):
    if not ms:
        return "-"
    return datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S")


def fmt_duration(ms):
    if ms < 1000:
        return f"{ms}ms"
    return f"{ms / 1000:.2f}s"


def build_html(cases):
    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "passed")
    failed = total - passed
    rate = (passed / total * 100) if total else 0
    total_ms = sum(c["duration_ms"] for c in cases)
    generated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 按模块分组
    groups = {}
    for c in cases:
        groups.setdefault(c["feature"], []).append(c)

    rows = []
    for feature, items in groups.items():
        rows.append(f'<h2 class="group">{escape(feature)}'
                    f'<span class="count">{len(items)} 条</span></h2>')
        rows.append('<table><thead><tr>'
                    '<th style="width:44%">用例名称</th><th>状态</th>'
                    '<th>场景</th><th>标记</th><th>耗时</th><th>执行时间</th>'
                    '</tr></thead><tbody>')
        for c in items:
            status = c["status"]
            badge_cls = "badge ok" if status == "passed" else "badge bad"
            rows.append(
                "<tr>"
                f'<td class="name">{escape(c["name"])}</td>'
                f'<td><span class="{badge_cls}">{STATUS_TEXT.get(status, status)}</span></td>'
                f'<td>{escape(c["story"] or "-")}</td>'
                f'<td>{escape(c["tag"] or "-")}</td>'
                f'<td>{fmt_duration(c["duration_ms"])}</td>'
                f'<td class="time">{fmt_time(c["start"])}</td>'
                "</tr>"
            )
        rows.append('</tbody></table>')

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>接口自动化测试报告</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:32px; background:#f5f7fa;
         font-family:"Microsoft YaHei","Segoe UI",Arial,sans-serif; color:#1f2937; }}
  .wrap {{ max-width:1080px; margin:0 auto; }}
  h1 {{ font-size:26px; margin:0 0 6px; color:#111827; }}
  .sub {{ color:#6b7280; font-size:13px; margin-bottom:24px; }}
  .cards {{ display:flex; gap:16px; flex-wrap:wrap; margin-bottom:28px; }}
  .card {{ flex:1; min-width:150px; background:#fff; border:1px solid #e5e7eb;
           border-radius:12px; padding:18px 20px; box-shadow:0 1px 3px rgba(0,0,0,.04); }}
  .card .label {{ font-size:13px; color:#6b7280; }}
  .card .value {{ font-size:30px; font-weight:700; margin-top:6px; }}
  .green {{ color:#059669; }} .red {{ color:#dc2626; }} .blue {{ color:#2563eb; }}
  .bar {{ height:10px; background:#e5e7eb; border-radius:6px; margin-top:10px; overflow:hidden; }}
  .bar > div {{ height:100%; background:#10b981; width:{rate:.1f}%; }}
  h2.group {{ font-size:17px; margin:26px 0 10px; color:#374151; }}
  .count {{ font-size:12px; font-weight:400; color:#9ca3af; margin-left:10px; }}
  table {{ width:100%; border-collapse:collapse; background:#fff;
           border:1px solid #e5e7eb; border-radius:10px; overflow:hidden; }}
  th {{ background:#f9fafb; text-align:left; font-size:13px; color:#6b7280;
        padding:11px 14px; border-bottom:1px solid #e5e7eb; }}
  td {{ padding:11px 14px; border-bottom:1px solid #f3f4f6; font-size:13px; }}
  tr:last-child td {{ border-bottom:none; }}
  .name {{ font-weight:600; color:#111827; }}
  .time {{ color:#9ca3af; font-size:12px; }}
  .badge {{ display:inline-block; padding:3px 10px; border-radius:12px; font-size:12px; }}
  .badge.ok {{ background:#d1fae5; color:#059669; }}
  .badge.bad {{ background:#fee2e2; color:#dc2626; }}
  .note {{ margin-top:28px; padding:14px 18px; background:#eff6ff;
           border-left:4px solid #3b82f6; border-radius:6px; font-size:13px; color:#1e40af; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>接口自动化测试报告</h1>
  <div class="sub">数据来源：reports/allure-results · 生成时间：{generated}</div>
  <div class="cards">
    <div class="card"><div class="label">用例总数</div><div class="value blue">{total}</div></div>
    <div class="card"><div class="label">通过</div><div class="value green">{passed}</div></div>
    <div class="card"><div class="label">失败 / 异常</div><div class="value red">{failed}</div></div>
    <div class="card"><div class="label">通过率</div><div class="value green">{rate:.0f}%</div>
      <div class="bar"><div></div></div></div>
    <div class="card"><div class="label">累计耗时</div><div class="value blue">{fmt_duration(total_ms)}</div></div>
  </div>
  {''.join(rows)}
  <div class="note">
    本报告由 <b>view_report.py</b> 直接读取 Allure 原始结果生成，无需安装 Allure 命令行工具。
    如需官方交互式报告（含趋势图、附件），可安装 Allure 后执行 <code>allure serve reports/allure-results</code>。
  </div>
</div>
</body>
</html>"""


def main():
    cases = load_cases()
    if not cases:
        print("[提示] 没有找到测试结果，请先运行：python run.py")
        return
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(build_html(cases))
    print(f"[OK] 报告已生成：{OUTPUT}")
    print(f"[OK] 共 {len(cases)} 条用例，正在打开浏览器…")
    webbrowser.open("file:///" + OUTPUT.replace("\\", "/"))


if __name__ == "__main__":
    main()
