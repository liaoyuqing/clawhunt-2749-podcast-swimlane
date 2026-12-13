# 复跑说明（证据）

本目录的日志全部是真机执行输出，未手工编辑。复跑命令都在仓库根目录执行。

## 环境

| 项 | 值 | 证据 |
|---|---|---|
| Python | 3.11.9 | `evidence/06-env.log` 第 1 行 |
| matplotlib | 3.9.2 | `evidence/06-env.log` 第 2 行 |
| pytest | 8.3.4 | `evidence/06-env.log` 第 3 行 |

依赖安装：`pip install -r requirements.txt`。没有 Node、没有 Graphviz、没有 mmdc，也不需要浏览器。

## 命令与预期输出

### 1. 模型规模自检

```bash
python scripts/check_model.py
```

预期（`evidence/01-check-model.log`）：

```
lanes: 7
nodes: 32
steps: 29
gateways: 2
edges: 37
states: 10
metrics: 12
problems: 0
```

### 2. 生成图与文档

```bash
python scripts/build_artifacts.py
```

打印每个制品的字节数（`evidence/02-build-artifacts.log`），并写出 `diagram/` 与 `docs/` 下的文件。
再次执行会覆盖同名文件，字节数应一致（图上不含时间戳）。

### 3. 清单核对

```bash
python scripts/list_artifacts.py
```

`evidence/03-artifact-files.log` 记录各文件字节数：mmd 4840、drawio 29021、
svg 471184、png 344479（2639×2179 像素）、pdf 180307；六份生成文档 705–9795 字节；mmd 共 150 行。

### 4. 测试

```bash
python -m pytest
```

预期（`evidence/04-pytest.log` 末行）：`31 passed`。三组测试覆盖：

- 模型契约 15 项：7 泳道、29 步骤、2 网关各至少两个分支、全图可达性、10 状态顺序、状态迁移引用、2 定时事件、1 子流程、7 阶段、12 指标、节点输入输出与承接系统非空。
- 制品 10 项：Mermaid 声明全部节点、drawio XML 可解析且 14 个泳道、连线数与模型一致、三种渲染件均大于 20KB、SVG 含节点与泳道 gid、生成文档行数。
- 指标 6 项：样本无金额字段、12 个指标齐全、5 个比率与其分子分母一致、单期均值复算。

### 5. 漏斗复算

```bash
python src/podcast_swimlane/funnel.py data/funnel_fixture.json
```

预期（`evidence/05-funnel.log`）：F1 6/2 = 3.0 期/月、F2 14770 次、F3 2250 UV、F4 143 条、
F5 107/143 = 74.8%、F6 67 条、F7 67/143 = 46.9%、F8 28/67 = 41.8%、F9 143/6 = 23.8 条/期、
F10 4/6 = 66.7%、F11 6/6 = 100.0%、F12 5/6 = 83.3%。

### 6. 验收条款逐条取证

```bash
python scripts/trace_ac.py
```

按 AC1–AC4 打印泳道数、步骤数、网关分支、队列入队与红线、10 个状态、定时事件、子流程入口（`evidence/07-ac-trace.log`）。

## 已知无害提示

生成 PDF 时 matplotlib 会向 stderr 打印 `MERG NOT subset; don't know how to subset; dropped`，
这是 CJK TrueType 字体子集化提示，不影响 SVG/PNG/PDF 的可读性。
