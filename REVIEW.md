# REVIEW · S1-BP-018 创始人播客生产发布与听众转化流程泳道图（订单 2749）

## 一、交付物核对

| 要求 | 交付件 | 是否存在 |
|---|---|---|
| drawio | `diagram/podcast-swimlane.drawio`（29021 字节，mxGraphModel 纯 XML） | 是 |
| PNG | `diagram/podcast-swimlane.png`（344479 字节，2639×2179 像素） | 是 |
| PDF | `diagram/podcast-swimlane.pdf`（180307 字节） | 是 |
| 步骤说明表 | `docs/03-step-io.md`（9795 字节，29 行步骤 + 输入/输出/承接系统/交接说明/验收条款） | 是 |
| 节目状态枚举表 | `docs/04-program-states.md`（2204 字节，10 状态 + 16 条迁移） | 是 |
| 嘉宾授权要点清单 | `docs/06-guest-authorization.md`（2945 字节，10 条判定） | 是 |
| 附加 | Mermaid 源、SVG、角色与阶段、漏斗指标、修订登记表、复跑说明 | 是 |

## 二、验收条款逐条复核

| AC | 要求 | 实现位置 | 实测 |
|---|---|---|---|
| 1 | ≥7 泳道、≥18 步骤、选题评审与嘉宾审阅两个排他网关 | model.py LANES/NODES/EDGES；mmd、svg | 7 泳道、29 步骤、2 网关；A1 两分支、G3 三分支（evidence/07 第 1–8 行） |
| 2 | AI 草稿连到复核队列并标注不得直接对外发送 | I1/I2 → P2，P2 → N1（note） | 入队 2 条、红线 1 条（evidence/07 第 9–12 行） |
| 3 | 10 个状态；T+7 / T+30 以定时事件表示 | STATES + O7/O8（kind=timer） | 10 状态、3 条 timer 连线含 1 条继续跟踪（evidence/07 第 13–17 行） |
| 4 | 留资到线索以子流程符号指向招商接待与参观流程 | P4 → S4 → P5 → SP1 | 子流程 1 个、入口 1 条（evidence/07 第 18–20 行） |

## 三、自检命令与结果

| 命令 | 结果 | 证据 |
|---|---|---|
| `python scripts/check_model.py` | 7/32/29/2/37/10/12，problems 0 | `evidence/01-check-model.log` |
| `python scripts/build_artifacts.py` | 图 5 件 + 文档 6 件全部写出 | `evidence/02-build-artifacts.log` |
| `python -m pytest` | 31 passed | `evidence/04-pytest.log` |
| `python src/podcast_swimlane/funnel.py data/funnel_fixture.json` | 12 个指标全部复算 | `evidence/05-funnel.log` |
| `python scripts/trace_ac.py` | 4 条 AC 证据齐 | `evidence/07-ac-trace.log` |

## 四、仓库卫生

- 无 `.git`（队列推送后由远端维护历史）、无 `.venv`、无 `__pycache__`、无 `.pytest_cache`（`.gitignore` 已覆盖）。
- 无连接串、无口令、无令牌；`stub_s1int.py` 不联网。
- 无本机绝对路径、无客户名称、无真实人名；示例企业与节目编号均为虚构。
- 正文与 README 不出现 40 位提交号，只写短 sha。

## 五、已知缺口

- 未使用 mmdc 渲染（本机无 mmdc 且其 PNG 渲染依赖本地 Chromium），改为按模型坐标用 matplotlib 渲染；SVG/PNG/PDF 与 Mermaid 源在节点、网关、定时、子流程上由测试逐项断言一致。
- 未附真实系统截图与真实运营数据；漏斗示例值只用于证明公式可复算。
- 嘉宾授权清单是流程要点，不替代法务标准文本。

## 六、复核入口

1. 打开 `diagram/podcast-swimlane.svg` 或 `diagram/podcast-swimlane.png` 看图；
2. 对照 `docs/02-roles-and-stages.md`、`docs/03-step-io.md` 核对角色、阶段与每步输入输出；
3. 按 `evidence/RERUN.md` 复跑四条命令；
4. 用 `evidence/07-ac-trace.log` 逐条比对验收条款。
