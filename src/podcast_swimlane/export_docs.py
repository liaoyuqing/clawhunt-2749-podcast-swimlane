"""从模型导出文档表格：角色与阶段、步骤输入输出、节目状态、漏斗指标、复现命令。"""

from __future__ import annotations

from pathlib import Path

from . import funnel
from .model import EDGES, LANES, METRICS, NODES, STAGES, STATES, STEP_KINDS, FOOTER, TITLE, VERSION

LANE_NAME = {lane.key: lane.name for lane in LANES}
LANE_ORDER = [lane.key for lane in LANES]


def _cell(value) -> str:
    return str(value).replace("|", "/").replace(chr(10), " ").strip()


def _stage_nodes(stage):
    picked = [node for node in NODES if node.band == stage.band and stage.col_from <= node.col <= stage.col_to]
    return sorted(picked, key=lambda node: (node.col, LANE_ORDER.index(node.lane)))


def roles_doc() -> str:
    lines = ["# 角色与阶段说明", ""]
    lines.append("本图共 7 条泳道、7 个阶段，每个阶段都跨泳道交接，交接物必须在下一个阶段开头可核验。")
    lines.append("")
    lines.append("## 一、角色（泳道）")
    lines.append("")
    lines.append("| 泳道 | 职责边界 | 本流程内步骤数 | 参与的阶段 |")
    lines.append("|---|---|---|---|")
    for lane in LANES:
        owned = [node for node in NODES if node.lane == lane.key]
        stages = sorted({stage.key for stage in STAGES for node in owned if node.band == stage.band and stage.col_from <= node.col <= stage.col_to})
        lines.append("| " + _cell(lane.name) + " | " + _cell(lane.duty) + " | " + str(len(owned)) + " | " + "、".join(stages) + " |")
    lines.append("")
    lines.append("## 二、阶段")
    lines.append("")
    lines.append("| 阶段 | 阶段带 | 步骤列 | 主导岗位 | 阶段交付物 |")
    lines.append("|---|---|---|---|---|")
    for stage in STAGES:
        members = [node for node in _stage_nodes(stage) if node.kind == "task"]
        if not members:
            members = [node for node in _stage_nodes(stage) if node.kind in STEP_KINDS]
        count = {}
        first = {}
        for node in members:
            count[node.lane] = count.get(node.lane, 0) + 1
            first.setdefault(node.lane, node.col)
        ranked = sorted(count, key=lambda key: (-count[key], first[key], LANE_ORDER.index(key)))
        lead = ranked[0] if ranked else "P"
        tail = [node for node in members if node.kind in ("task", "queue", "timer", "subprocess")]
        output = tail[-1].outputs if tail else "无"
        lines.append(
            "| " + stage.key + " " + _cell(stage.name) + " | " + ("A" if stage.band == 1 else "B")
            + " | " + str(stage.col_from) + " 至 " + str(stage.col_to)
            + " | " + _cell(LANE_NAME[lead]) + " | " + _cell(output) + " |"
        )
    lines.append("")
    lines.append("阶段带 A 与阶段带 B 是同一张图的两层：A 层到 A3 结束在 AI 草稿入队，B 层从 A4 校对开始，两层在 P2 复核队列处交接。")
    lines.append("")
    return chr(10).join(lines)


def steps_doc() -> str:
    lines = ["# 每步输入输出与承接系统", ""]
    lines.append("表格由 model.py 自动生成，共 " + str(len(NODES)) + " 个节点，输入、输出、承接系统与交接说明见下。判定口径写在「交接说明」列，验收时按列核对。")
    lines.append("")
    for stage in STAGES:
        lines.append("## " + stage.key + " " + stage.name + "（阶段带 " + ("A" if stage.band == 1 else "B") + "）")
        lines.append("")
        lines.append("| 编号 | 名称 | 责任岗位 | 输入 | 输出 | 承接系统 | 交接说明 | AC |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for node in _stage_nodes(stage):
            lines.append(
                "| " + node.nid + " | " + _cell(node.title) + " | " + _cell(LANE_NAME[node.lane])
                + " | " + _cell(node.inputs) + " | " + _cell(node.outputs) + " | " + _cell(node.systems)
                + " | " + _cell(node.note or "—") + " | " + _cell(node.ac or "—") + " |"
            )
        lines.append("")
    lines.append("## 边界说明")
    lines.append("")
    lines.append("- 承接系统列写的是系统名与动作，不写接口地址、账号与密钥；配置只从环境变量读取。")
    lines.append("- S1-INT 尚未交付，与本流程的两处对接（选题来源采集、修订来源回填）用接口桩先行，见 README「依赖与接口桩」。")
    lines.append("- 全流程不做金额计算，AI 也不计算任何金额；样本数据全部虚构。")
    lines.append("")
    return chr(10).join(lines)


def states_doc() -> str:
    lines = ["# 节目状态枚举表", ""]
    lines.append("10 个状态，状态之间只允许表内列出的迁移；下架是唯一终态，已发布可下架，其他状态不可直接跳到已发布。")
    lines.append("")
    lines.append("| 状态 | 含义 | 进入条件 | 出口（下一状态） | 承接系统 |")
    lines.append("|---|---|---|---|---|")
    for state in STATES:
        lines.append(
            "| " + state.key + " " + _cell(state.name) + " | " + _cell(state.meaning)
            + " | " + _cell(state.enter) + " | " + _cell(state.leave) + " | " + _cell(state.systems) + " |"
        )
    lines.append("")
    return chr(10).join(lines)


def metrics_doc() -> str:
    payload = funnel.load()
    result = funnel.compute(payload)
    lines = ["# 转化漏斗指标定义", ""]
    lines.append("12 个指标覆盖产能、触达、留资、线索、接待与流程质量六段；每个指标都给出分子、分母与统计周期，样本见 data/funnel_fixture.json（全部虚构）。")
    lines.append("")
    lines.append("| 指标 | 名称 | 公式 | 数据来源 | 统计时点 | 责任岗位 | 口径提醒 |")
    lines.append("|---|---|---|---|---|---|---|")
    for metric in METRICS:
        lines.append(
            "| " + metric.mid + " | " + _cell(metric.name) + " | " + _cell(metric.formula)
            + " | " + _cell(metric.source) + " | " + _cell(metric.when) + " | " + _cell(metric.owner)
            + " | " + _cell(metric.caution) + " |"
        )
    lines.append("")
    lines.append("## 虚构样本实测值")
    lines.append("")
    lines.append("样本周期：" + _cell(payload.get("period", "")) + "；样本期数：" + str(len(payload["episodes"])) + " 期。" )
    lines.append("")
    lines.append("| 指标 | 名称 | 分子 | 分母 | 实测值 |")
    lines.append("|---|---|---|---|---|")
    for mid in sorted(result, key=lambda key: int(key[1:])):
        item = result[mid]
        den = "—" if item["den"] is None else str(item["den"])
        if item["unit"] == "比率":
            shown = "—" if item["value"] is None else format(item["value"] * 100, ".1f") + "%"
        elif item["den"] is None:
            shown = str(item["value"]) + " " + item["unit"]
        else:
            # 非比率的分母指标（F1 期/月、F9 条/期）按数值加单位显示，不能乘 100
            shown = "—" if item["value"] is None else format(item["value"], ".1f") + " " + item["unit"]
        lines.append("| " + mid + " | " + _cell(item["name"]) + " | " + str(item["num"]) + " | " + den + " | " + shown + " |")
    lines.append("")
    lines.append("## 计算命令")
    lines.append("")
    lines.append("```")
    lines.append("# 仓库根目录执行；直接按路径跑脚本，不依赖 PYTHONPATH")
    lines.append("python src/podcast_swimlane/funnel.py data/funnel_fixture.json")
    lines.append("```")
    lines.append("")
    return chr(10).join(lines)


def verification_doc() -> str:
    lines = ["# 复现命令与预期输出", ""]
    lines.append("全部命令在仓库根目录执行；解释器为 CPython 3.11，依赖见 requirements.txt。")
    lines.append("")
    lines.append("| 命令 | 作用 | 预期输出 |")
    lines.append("|---|---|---|")
    rows = [
        ("python scripts/check_model.py", "模型规模与自检", "problems: 0，退出码 0"),
        ("python scripts/build_artifacts.py", "生成 Mermaid、drawio、SVG/PNG/PDF 与文档表格", "逐行打印文件名与字节数"),
        ("python -m pytest -q", "模型、制品、指标一致性测试", "全部通过，无 failed"),
        ("python src/podcast_swimlane/funnel.py data/funnel_fixture.json", "漏斗指标计算", "F1 至 F12 一行一项"),
    ]
    for command, action, expect in rows:
        lines.append("| `" + command + "` | " + action + " | " + expect + " |")
    lines.append("")
    lines.append("Mermaid 源文件本次未用 mmdc 渲染（本机 mmdc 缺 Chrome），结构以 SVG/PNG/PDF 为准，说明见 README。")
    lines.append("")
    return chr(10).join(lines)




def revisions_doc() -> str:
    lines = ["# 修订记录与开放项", ""]
    lines.append("| 版本 | 日期 | 变更 | 来源 |")
    lines.append("|---|---|---|---|")
    lines.append("| r1 | 订单交付首版 | 建立 " + str(len(LANES)) + " 泳道、" + str(len(STAGES)) + " 阶段、"
                 + str(len(NODES)) + " 节点、" + str(len(EDGES)) + " 条连线、"
                 + str(len(STATES)) + " 个状态、" + str(len(METRICS)) + " 个漏斗指标 | 订单原文与统一技术约定 |")
    lines.append("")
    lines.append("## 开放项")
    lines.append("")
    lines.append("- S1-INT（调研与访谈工具）未交付：选题来源采集、修订来源回填两处先用接口桩（src/podcast_swimlane/stub_s1int.py），联调时只替换实现。")
    lines.append("- 访谈纪要、SOP 卡片尚未提供：流程图以订单原文为准，收到纪要后按同一套 AC 复核并升级为 r2。")
    lines.append("- Mermaid 源文件未用 mmdc 渲染：本机 mmdc 缺 Chrome，正式图以 SVG/PNG/PDF 为准。")
    lines.append("")
    lines.append("## 数据声明")
    lines.append("")
    lines.append("- 图中节目、企业与嘉宾名称全部虚构，仅作示例；不含真实企业名、真实个人信息与客户名。")
    lines.append("- 全流程不做金额计算，AI 不计算任何金额；配置与密钥只从环境变量读取，不写进仓库与图。")
    lines.append("")
    return chr(10).join(lines)


def write(out_dir) -> list:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    mapping = {
        "02-roles-and-stages.md": roles_doc,
        "03-step-io.md": steps_doc,
        "04-program-states.md": states_doc,
        "05-funnel-metrics.md": metrics_doc,
        "07-revisions.md": revisions_doc,
        "08-verification.md": verification_doc,
    }
    written = []
    for name, builder in mapping.items():
        target = out / name
        target.write_text(builder(), encoding="utf-8", newline="\n")
        written.append(target)
    return written


if __name__ == "__main__":
    for item in write(Path(__file__).resolve().parents[2] / "docs"):
        print(item.name)
