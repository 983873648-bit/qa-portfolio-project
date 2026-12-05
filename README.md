# 电商接口自动化测试框架（个人简历项目）

基于公开电商靶场 DummyJSON，从零搭建的接口自动化测试框架。覆盖登录、商品、购物车、用户四大业务模块，实现数据驱动、参数关联、响应+数据库双校验、契约校验、可视化报告与 CI 定时回归。

## 一、项目背景与目标

- **背景**：电商系统接口多、迭代快，手工回归成本高、易遗漏。需要一个可复用的自动化框架提升回归效率。
- **目标**：搭建一套分层解耦的接口自动化框架，覆盖核心业务接口，支持快速回归与缺陷提前发现。
- **靶场**：`https://dummyjson.com`（公开电商 API，含商品/购物车/用户/鉴权）。

## 二、技术栈

| 工具 | 作用 | 选型理由 |
|---|---|---|
| Python 3.11+ | 编程语言 | 测试岗主流语言 |
| pytest | 测试框架 | 参数化、fixture、标记生态成熟（GitHub ~15k star） |
| requests | HTTP 客户端 | 事实标准（~53k star） |
| PyYAML | 数据驱动 | 用例与代码分离 |
| Allure | 可视化报告 | 层级化展示、面试可展示 |
| jsonschema | 契约校验 | 校验响应结构 |
| SQLite | 影子库 | 演示数据库落库校验（靶场无真实库） |
| GitHub Actions | CI | 提交触发 + 定时回归 + 失败告警 |

## 三、目录结构

```
qa-portfolio-project/
├── conf/                 配置层：多环境、路径、账号
│   └── config.py
├── common/               公共层
│   ├── http_client.py    请求封装（Session/超时/鉴权/日志）
│   ├── yaml_loader.py    YAML 读取
│   ├── extract.py        自研 JSON 提取器
│   ├── extract_store.py  变量池（参数关联）
│   ├── assertions.py     断言引擎（状态码/字段/文本/Schema）
│   ├── db_client.py      数据库校验（SQLite 影子库）
│   └── logger.py         日志模块
├── data/                 数据层
│   ├── login.yaml        登录用例
│   ├── product.yaml      商品用例
│   ├── cart.yaml         购物车用例
│   ├── user.yaml         用户用例
│   ├── schemas.yaml      JSON Schema 契约
│   ├── extract.yaml      运行时变量池（gitignore）
│   └── shadow.db         影子库（gitignore）
├── testcases/            用例层
│   ├── test_login.py
│   ├── test_product.py
│   ├── test_cart.py
│   └── test_user.py
├── docs/                 文档体系
│   ├── 01-项目背景与测试范围.md
│   ├── 02-测试用例设计.md
│   ├── 03-执行记录.md
│   ├── 04-缺陷跟踪.md
│   └── 05-总结报告.md
├── reports/              Allure 结果
├── logs/                 运行日志
├── conftest.py           session fixture + 全局钩子
├── pytest.ini            pytest 配置
├── run.py                统一入口
└── requirements.txt
```

## 四、快速开始

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python run.py                  # 全量测试
pytest -m smoke                # 只跑冒烟
allure serve reports/allure-results   # 查看报告（需另装 allure 命令行）
```

切换环境：`set QA_ENV=dev`（Windows）/ `export QA_ENV=dev`（macOS/Linux）。

## 五、核心能力

- **多环境切换**：`conf/config.py` 的 `ENV` 或环境变量 `QA_ENV` 一行切换
- **session 级 token 复用**：`conftest.py` 登录一次，全用例共享
- **数据驱动**：用例数据在 YAML，新增用例不动代码
- **参数关联**：变量池 + `{变量名}` 路径渲染
- **双校验**：响应断言 + SQLite 影子库 SQL 断言
- **契约校验**：JSON Schema 验证响应结构
- **用例分级**：smoke / regression / 模块标记
- **CI**：提交触发 + 每日定时 + 失败告警 + 报告归档 14 天

## 六、说明

靶场是公开服务，影子库用于演示数据库校验机制。真实企业中把 `db_client.connect()` 换成 PyMySQL 连接真实库即可，上层调用不变。测试账号为靶场官方公开示例账号。
