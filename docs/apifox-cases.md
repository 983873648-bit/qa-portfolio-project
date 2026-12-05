# Apifox 接口调试记录

> 阶段 2 产出：用 Apifox 手工调通接口、设计用例，确认每条接口的预期结果，再据此编写阶段 3 的 YAML + pytest 自动化脚本。
> 调试时间：2026-12-03 ~ 2026-12-04　|　工具：Apifox　|　靶场：DummyJSON 公开测试 API

---

## 一、环境配置

| 项 | 值 |
|---|---|
| baseUrl（环境变量） | `https://dummyjson.com` |
| 鉴权方式 | Bearer Token（`Authorization: Bearer <accessToken>`） |
| 测试账号 | `emilys` / `emilyspass`（靶场公开账号） |

> 说明：本机调试走的是"完整 URL"方式（路径框直接填 `https://dummyjson.com/...`），环境变量 `baseUrl` 已配置备用，两者选其一即可，不要混填。

---

## 二、调试用例清单（共 8 条）

### 正常用例（6 条）

| 序号 | 用例名 | 方法 | 路径 | 参数位置与内容 | 预期状态码 | 关键返回 |
|---|---|---|---|---|---|---|
| 1 | 商品列表-正常 | GET | /products | Params: `limit=5` | 200 | `products[0].id=1` |
| 2 | 登录-正常 | POST | /auth/login | Body(json): `{"username":"emilys","password":"emilyspass"}` | 200 | `accessToken`、`username=emilys` |
| 3 | 当前用户-带token | GET | /auth/me | Headers: `Authorization: Bearer <accessToken>` | 200 | `username=emilys`、`email` |
| 4 | 购物车加购-正常 | POST | /carts/add | Body(json): `{"userId":1,"products":[{"id":1,"quantity":2}]}` | 201 | `id=209`、`quantity=2`、`total=19.98` |
| 5 | 用户列表-正常 | GET | /users | Params: `limit=5` | 200 | `users` 数组 |
| 6 | 商品详情-正常 | GET | /products/1 | 无 | 200 | `id=1`、`title=Essence Mascara...` |

### 异常/鉴权用例（3 条，简历加分项）

| 序号 | 用例名 | 方法 | 路径 | 参数 | 预期状态码 | 预期错误原文 |
|---|---|---|---|---|---|---|
| 7 | 当前用户-错误token | GET | /auth/me | Headers: `Authorization: Bearer wrongtoken123` | 401 | `Invalid/Expired Token!` |
| 8 | 当前用户-未带token | GET | /auth/me | Headers 留空 | 401 | `Access Token is required` |

> 补充：以上 8 条为本机实际调通并存库的用例。项目自动化脚本中另外覆盖了「登录-错密码 400」「商品不存在 404」「空购物车 400」等异常场景（见 `02-测试用例设计.md`），可在后续用 Apifox 补齐调试记录。

---

## 三、重点：三条鉴权对比用例

同一个接口 `/auth/me`，三种 token 状态得到三种结果——这是本项目最能体现"测试设计思维"的一组用例：

| 用例 | token 状态 | 结果 | 证明什么 |
|---|---|---|---|
| 当前用户-带token | 正确的 Bearer token | **200** + 用户信息 | 正确鉴权可访问 |
| 当前用户-错误token | `Bearer wrongtoken123` | **401** `Invalid/Expired Token!` | 伪造 token 被拒绝 |
| 当前用户-未带token | 完全不带 | **401** `Access Token is required` | 无凭证被拦截 |

面试可讲点：这组用例验证了鉴权接口的"正向 + 反向"两条边界，证明系统既不会误放行、也不会误拒绝合法请求。在自动化脚本中，由 `conftest.py` 的 session 级 fixture 统一登录并复用 token，对应这里的"带token"场景。

---

## 四、调试过程记录：一次真实的"预期与现实不符"排查

**现象**：做"当前用户-未带token"用例时，Headers 明明留空，接口却返回 **200** 和用户信息（预期 401）。

**排查步骤**：

1. 用 Python 直接请求靶场验证基线：不带 header → 401 `Access Token is required`；带错误 token → 401 `Invalid/Expired Token!`。确认**问题在 Apifox 配置，不在靶场**。
2. 先点响应区"控制台"想看请求头——发现控制台是脚本调试输出区，看不到请求头（排除此路）。
3. 改用**差分验证（覆盖法）**：在 Headers 手填一个明显错误的 `Authorization: Bearer wrongtoken123`，发送 → 返回 **401 `Invalid/Expired Token!`**。结果发生变化，证明之前确实有一个隐藏的有效 token 在生效，且手填 Header 能覆盖它。
4. 新建**干净接口**、Headers 严格留空，重新发送 → 得到预期的 **401 `Access Token is required`**。定位结论：此前是在已保存接口上改来改去，残留了隐藏的 Header 配置。

**沉淀的经验**（可直接写进简历/面试）：

- 遇到"预期 200 却 401"或"预期 401 却 200"，先**用最小依赖的脚本验证服务端真实行为**，把问题范围锁定在工具配置还是服务端。
- 用"**灌错误值看结果是否变化**"的差分法，可以在看不到内部配置时反推出隐藏参数是否存在。
- 调试接口时，**新建干净接口**比在旧接口上反复改更可靠——旧的后置操作/Header 会残留，污染用例。

---

## 五、调试截图归档

真实 Apifox 界面截图保存在 `docs/screenshots/`：

| 截图 | 对应用例 | 状态 |
|---|---|---|
| `01-商品列表-正常-200.png` | 商品列表-正常 | 200 / 通过 |
| `02-当前用户-带token-200.png` | 当前用户-带token | 200 / 通过 |
| `03-当前用户-错误token-401.png` | 当前用户-错误token | 401 / Invalid/Expired Token! |
| `04-当前用户-未带token-401.png` | 当前用户-未带token | 401 / Access Token is required |
| `05-购物车加购-正常-201.png` | 购物车加购-正常 | 201 / id=209 |

---

## 六、从调试到自动化的映射

阶段 2 手工调通的每条用例，都在阶段 3 有对应的自动化实现：

| Apifox 手工用例 | 自动化文件 | YAML 数据 |
|---|---|---|
| 登录-正常 | `testcases/test_login.py` | `data/login.yaml` |
| 当前用户-带token | `testcases/test_login.py`（session fixture） | 同上 |
| 商品列表/详情-正常 | `testcases/test_product.py` | `data/product.yaml` |
| 购物车加购-正常 | `testcases/test_cart.py` | `data/cart.yaml` |
| 用户列表-正常 | `testcases/test_user.py` | `data/user.yaml` |
| 鉴权异常（错误/未带 token） | `testcases/test_user.py` | `data/user.yaml` |

这体现了接口测试的标准路径：**先在工具里手工调通、确认预期 → 再把用例固化成脚本自动回归**。手动是"探路"，自动是"复制探路的成果反复跑"。
