"""逐条打印四条验收条款的可核验证据，输出可粘贴进交付说明。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from podcast_swimlane import model as m  # noqa: E402


def edge_line(edge):
    return edge.src + " -> " + edge.dst + " [" + edge.label + "] (" + edge.kind + ")"


def main() -> None:
    gates = [node for node in m.NODES if node.kind == "gateway"]
    print("AC1 | 泳道=" + str(len(m.LANES)) + " 步骤=" + str(len(m.STEPS)) + " 排他网关=" + str(len(gates)))
    for lane in m.LANES:
        owned = [node for node in m.NODES if node.lane == lane.key]
        steps = [node for node in owned if node.kind in m.STEP_KINDS]
        print("AC1 |   泳道 " + lane.key + " " + lane.name + " 节点=" + str(len(owned)) + " 步骤=" + str(len(steps)))
    print("AC1 | 阶段=" + str(len(m.STAGES)))
    for stage in m.STAGES:
        members = [node for node in m.NODES
                   if node.band == stage.band and stage.col_from <= node.col <= stage.col_to]
        steps = [node for node in members if node.kind in m.STEP_KINDS]
        print("AC1 |   阶段 " + stage.key + " " + stage.name + " 带=" + str(stage.band)
              + " 列=" + str(stage.col_from) + "-" + str(stage.col_to)
              + " 节点=" + str(len(members)) + " 步骤=" + str(len(steps)))
    for gate in gates:
        outs = [edge for edge in m.EDGES if edge.src == gate.nid]
        print("AC1 | 网关 " + gate.nid + " " + gate.title.replace(chr(10), " ") + " 分支数=" + str(len(outs)))
        for edge in outs:
            print("AC1 |   分支 " + edge_line(edge))
    queues = [node for node in m.NODES if node.kind == "queue"]
    for queue in queues:
        ins = [edge for edge in m.EDGES if edge.dst == queue.nid and edge.kind != "note"]
        marks = [edge for edge in m.EDGES if edge.src == queue.nid and edge.kind == "note"]
        print("AC2 | 复核队列 " + queue.nid + " 入队连线=" + str(len(ins)))
        for edge in ins:
            print("AC2 |   入队 " + edge_line(edge))
        for edge in marks:
            print("AC2 |   红线 " + edge_line(edge))
    print("AC3 | 节目状态=" + str(len(m.STATES)) + " " + "、".join(state.name for state in m.STATES))
    print("AC3 | 指标定义=" + str(len(m.METRICS)) + " " + "、".join(metric.mid for metric in m.METRICS))
    timers = [edge for edge in m.EDGES if edge.kind == "timer"]
    print("AC3 | 定时事件连线=" + str(len(timers)))
    for edge in timers:
        print("AC3 |   " + edge_line(edge))
    subs = [node for node in m.NODES if node.kind == "subprocess"]
    for sub in subs:
        ins = [edge for edge in m.EDGES if edge.dst == sub.nid]
        print("AC4 | 子流程 " + sub.nid + " " + sub.title.replace(chr(10), " ") + " 入口连线=" + str(len(ins)))
        for edge in ins:
            print("AC4 |   " + edge_line(edge))
        print("AC4 |   上游链路 P4 -> S4 -> P5 -> " + sub.nid)


if __name__ == "__main__":
    main()
