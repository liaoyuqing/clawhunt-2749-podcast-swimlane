# 创始人播客生产发布与听众转化流程泳道图（S1-BP-018）

把「创始人播客」从选题到听众转化的一次完整生产链路，画成一张可直接贴进需求评审的泳道图，并把每一步的输入、输出、承接系统、角色职责与判定口径写成可核对的表格。

本仓库交付的是流程设计文档与可复现的作图工程：泳道图有 Mermaid 源、drawio 源与 SVG/PNG/PDF 三种渲染件，说明文档与图中的节点同源于一份模型文件，改一处不会出现图文打架。

## 一、交付物

| 文件 | 内容 |
|---|---|
| `diagram/podcast-swimlane.mmd` | Mermaid 源文件（泳道即 subgraph，29 个步骤、2 个排他网关、2 个定时事件、1 个子流程、10 个状态标注） |
| `diagram/podcast-swimlane.svg` / `.png` / `.pdf` | 渲染件，由 `src/podcast_swimlane/render.py` 按模型坐标绘制 |
| `diagram/podcast-swimlane.drawio` | 纯 XML 的 drawio 工程文件，可直接在 draw.io 打开继续编辑 |
| `docs/02-roles-and-stages.md` | 7 个角色（含职责与决策边界）与 7 个阶段（含 SLA 与阶段门） |
| `docs/03-step-io.md` | 29 个步骤的输入、输出、承接系统、交接说明与对应验收条款 |
| `docs/04-program-states.md` | 10 个节目状态、进入/离开条件与 16 条状态迁移 |
| `docs/05-funnel-metrics.md` | 12 个转化漏斗指标的定义、公式、数据来源、统计时点、归属与误读提示 |
| `docs/06-guest-authorization.md` | 嘉宾授权要点清单（10 条判定 + 撤回与下架机制） |
| `docs/07-revisions.md` | 修订登记表与改版触发点 |
| `docs/08-verification.md` | 自检清单与命令实测记录 |

## 二、目录结构

```
podcast-swimlane/
  src/podcast_swimlane/
    model.py           单一事实源：泳道、节点、连线、阶段、状态、迁移、指标
    render.py          按模型坐标渲染 SVG/PNG/PDF（matplotlib）
    emit_mermaid.py    生成 Mermaid 源
    emit_drawio.py     生成 drawio XML
    export_docs.py     由模型生成说明文档表格
    funnel.py          漏斗指标计算（只依赖标准库）
    stub_s1int.py      外部系统接口桩（不联网、不读写真实业务库）
  scripts/
    build_artifacts.py 一键生成图与文档，并打印字节数
    check_model.py     打印模型规模与自检问题数
  data/funnel_fixture.json  6 期虚构样本数据
  docs/                     说明文档
  diagram/                  图源与渲染件
  tests/                    模型契约、制品、指标三类测试
```

## 三、依赖与运行环境

- Python 3.11 及以上；第三方依赖只有 `matplotlib` 与 `pytest`（见 `requirements.txt`）。
- 生成 Mermaid 与 drawio 源文件不需要 Node、不需要 Graphviz、不需要 mmdc。
- 渲染 SVG/PNG/PDF 不需要浏览器：本工程用 matplotlib 直接绘制，中文字体优先取 Microsoft YaHei，缺失时回退 SimHei / Noto Sans CJK SC。
- 说明：本机没有安装 mmdc，且 mmdc 渲染 PNG 需要本地 Chromium 或 Puppeteer；本工程改为按模型坐标渲染，输出的 SVG 与 Mermaid 源在节点、网关、定时事件、子流程上一一对应，由测试逐项断言。

## 四、生成与校验

```bash
# 1) 生成全部图与文档（在仓库根目录执行）
python scripts/build_artifacts.py

# 2) 打印模型规模与自检问题数
python scripts/check_model.py

# 3) 跑测试（模型契约 + 制品 + 指标）
python -m pytest -q

# 4) 单独算一遍漏斗指标
python -m podcast_swimlane.funnel data/funnel_fixture.json
```

测试需要能导入 `src/` 下的包：`tests/conftest.py` 已把 `src` 加入 `sys.path`，直接 `python -m pytest -q` 即可；若从别的目录跑，设 `PYTHONPATH` 指向 `src`。

## 五、图的结构

- 7 条岗位泳道：创始人、内容负责人、剪辑与制作、运营与增长、设计与开发、平台与数据、管理层。
- 7 个阶段 A0–A6：选题立项、嘉宾邀约与授权、录制准备、录制、后期制作与审核、发布上线、听众互动与转化。
- 图分上下两条阶段带（A0–A3、A4–A6），每条带里 7 条泳道各出现一次，横向 13 列；阶段带用底色块标注，跨带连线用三折线绕行，避免穿过节点。
- 2 个排他网关：A1 月度选题评审（立项 / 搁置）、G3 嘉宾审阅（同意 / 修改）。
- 2 个定时事件：T+7 天效果复盘、T+30 天转化复盘，由发布节点触发。
- 1 个子流程：招商接待与参观流程，由招商内容节点指向，折叠画法。
- 1 条红线标注：向嘉宾送审的文字稿不得直接对外发送，只能经复核队列出库。

## 六、验收条款对照

| 条款 | 要求 | 落点 |
|---|---|---|
| AC1 | 泳道图覆盖 7 个角色与 7 个阶段，每步落在具体泳道与阶段内 | `diagram/podcast-swimlane.mmd`、`diagram/podcast-swimlane.svg`、`docs/02-roles-and-stages.md` |
| AC2 | 步骤数不少于 18，含至少 1 个网关与分支条件、2 个定时事件 | 29 个步骤、2 个网关、2 个定时事件，`docs/03-step-io.md` |
| AC3 | 每步给出输入、输出与承接系统 | `docs/03-step-io.md` 的输入/输出/承接系统三列 |
| AC4 | 转化漏斗指标有定义与公式，示例值可复算 | `docs/05-funnel-metrics.md`、`src/podcast_swimlane/funnel.py`、`data/funnel_fixture.json` |

## 七、数据与合规

- 示例数据全部虚构：企业名、节目编号、人名一律不出现真实主体；授权台账只存岗位，不存姓名与手机号。
- 不包含任何连接串、口令或密钥；`stub_s1int.py` 只做接口签名与字段校验，不发起网络请求。
- 渲染件不含本机绝对路径；仓库不含 `.git`、`.venv`、`__pycache__` 之外的临时产物（见 `.gitignore`）。

## 八、已知限制

- 渲染件为静态位图与矢量图，不可拖拽编辑；需要继续排版时用 `diagram/podcast-swimlane.drawio`。
- 未包含真实系统截图与真实运营数据，指标示例值只用于验证公式可复算。
- 嘉宾授权清单是流程要点，不替代法务出具的标准授权书文本。

