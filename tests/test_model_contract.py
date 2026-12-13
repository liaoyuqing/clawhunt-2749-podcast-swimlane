"""模型契约：泳道、步骤、网关、状态、定时事件、子流程与可达性。"""

from __future__ import annotations

from podcast_swimlane.model import (
    EDGES,
    LANES,
    METRICS,
    NODE_BY_ID,
    NODES,
    STAGES,
    STATES,
    STEP_KINDS,
    TRANSITIONS,
    problems,
)


def _kind(kind):
    return [node for node in NODES if node.kind == kind]


def test_model_selfcheck_clean():
    assert problems() == []


def test_seven_lanes_with_expected_names():
    assert len(LANES) == 7
    names = {lane.name for lane in LANES}
    for expected in ("内容负责人（制片）", "运营", "会员经理", "管理层", "员工 AI 助手", "会员空间平台"):
        assert any(expected in name for name in names), expected
    assert any("嘉宾" in name for name in names)


def test_step_count_at_least_eighteen():
    steps = [node for node in NODES if node.kind in STEP_KINDS]
    assert len(steps) >= 18
    assert len(steps) == 29


def test_two_exclusive_gateways():
    gateways = _kind("gateway")
    assert len(gateways) == 2
    titles = " ".join(node.title for node in gateways)
    assert "排他网关" in titles
    assert "选题" in titles and "嘉宾" in titles


def test_each_gateway_has_two_way_branches():
    for node in _kind("gateway"):
        outgoing = [edge for edge in EDGES if edge.src == node.nid]
        assert len(outgoing) >= 2, node.nid
        labels = [edge.label for edge in outgoing if edge.label]
        assert len(labels) == len(outgoing), node.nid
    a1 = [edge.label for edge in EDGES if edge.src == "A1"]
    g3 = [edge.label for edge in EDGES if edge.src == "G3"]
    assert any("立项" in label for label in a1) and any("搁置" in label for label in a1)
    assert any("同意" in label for label in g3) and any("修改" in label for label in g3)


def test_every_node_reachable_from_start():
    seen = {"ST"}
    frontier = ["ST"]
    while frontier:
        current = frontier.pop()
        for edge in EDGES:
            if edge.src == current and edge.dst not in seen:
                seen.add(edge.dst)
                frontier.append(edge.dst)
    assert seen == {node.nid for node in NODES}


def test_every_branch_reaches_a_sink():
    out = {}
    for edge in EDGES:
        out.setdefault(edge.src, []).append(edge.dst)
    memo = {}

    def reaches_end(nid, stack=()):
        if nid in memo:
            return memo[nid]
        if nid in stack:
            return False
        if not out.get(nid):
            memo[nid] = NODE_BY_ID[nid].kind in ("end", "subprocess", "note")
            return memo[nid]
        memo[nid] = any(reaches_end(nxt, stack + (nid,)) for nxt in out[nid])
        return memo[nid]

    for node in NODES:
        if node.kind == "end":
            continue
        assert reaches_end(node.nid), node.nid


def test_ai_drafts_go_to_review_queue_and_never_out_directly():
    assert NODE_BY_ID["P2"].kind == "queue"
    assert "复核队列" in NODE_BY_ID["P2"].title
    assert any(edge.src == "I1" and edge.dst == "P2" for edge in EDGES)
    assert any(edge.src == "I2" and edge.dst == "P2" for edge in EDGES)
    note = NODE_BY_ID["N1"]
    assert note.kind == "note"
    assert "不得" in note.title and "对外发送" in note.title
    assert any(edge.src == "P2" and edge.dst == "N1" for edge in EDGES)
    assert "四类草稿" in NODE_BY_ID["N1"].inputs
    for draft in ("文字稿", "shownotes", "章节轴", "金句卡"):
        assert draft in NODE_BY_ID["N1"].inputs, draft


def test_ten_program_states_in_order():
    assert len(STATES) == 10
    names = [state.name for state in STATES]
    assert names == [
        "选题中", "已立项", "邀约中", "待录制", "后期中",
        "待审核", "待嘉宾确认", "已排期", "已发布", "已下架",
    ]


def test_state_transitions_reference_known_states():
    known = {state.key for state in STATES}
    assert len(TRANSITIONS) >= 10
    assert {row.src for row in TRANSITIONS} == known - {"archived"}
    for row in TRANSITIONS:
        assert row.src in known, row
        assert row.dst in known, row


def test_two_timer_events_after_publish():
    timers = _kind("timer")
    assert len(timers) == 2
    days = " ".join(node.title for node in timers)
    assert "T+7" in days and "T+30" in days
    timer_edges = [edge for edge in EDGES if edge.kind == "timer"]
    assert "O4" in {edge.src for edge in timer_edges}
    assert {"O7", "O8"} <= {edge.dst for edge in timer_edges}


def test_subprocess_points_to_investment_reception():
    subs = _kind("subprocess")
    assert len(subs) == 1
    sub = subs[0]
    assert "招商" in sub.title and "参观" in sub.title
    assert any(edge.dst == sub.nid for edge in EDGES)


def test_stages_cover_both_bands():
    assert len(STAGES) == 7
    assert {stage.band for stage in STAGES} == {1, 2}
    for stage in STAGES:
        assert stage.col_from <= stage.col_to
        members = [node for node in NODES if node.band == stage.band and stage.col_from <= node.col <= stage.col_to]
        assert members, stage.key


def test_metrics_cover_twelve_definitions():
    assert len(METRICS) == 12
    assert [metric.mid for metric in METRICS] == ["F" + str(index) for index in range(1, 13)]
    for metric in METRICS:
        assert any(token in metric.formula for token in ("÷", "+", "条数", "合计")), metric.mid


def test_nodes_carry_io_and_systems():
    for node in NODES:
        if node.kind in ("start", "end", "note"):
            continue
        assert node.inputs.strip(), node.nid
        assert node.outputs.strip(), node.nid
        assert node.systems.strip(), node.nid
