"""制品一致性：Mermaid、drawio、SVG/PNG/PDF 与 docs 表格必须与模型逐项对齐。"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET

from podcast_swimlane import emit_drawio, emit_mermaid, export_docs, render
from podcast_swimlane.model import EDGES, LANES, NODES, STATES


def test_mermaid_declares_every_node_and_lane():
    text = emit_mermaid.render()
    assert text.startswith("%%")
    assert "flowchart LR" in text
    for lane in LANES:
        assert "subgraph LANE_" + lane.key in text
    for node in NODES:
        assert re.search(r"^\s{4}" + node.nid + r"[\[\({]", text, re.MULTILINE), node.nid


def test_mermaid_marks_gateways_and_timers():
    text = emit_mermaid.render()
    assert text.count("{") >= 2
    for node in NODES:
        if node.kind == "gateway":
            assert node.nid + "{" in text
        if node.kind == "timer":
            assert node.nid + "([" in text
        if node.kind == "subprocess":
            assert node.nid + "[[" in text


def test_drawio_is_well_formed_and_complete():
    text = emit_drawio.render()
    root = ET.fromstring(text)
    cells = list(root.iter("mxCell"))
    vertices = [cell for cell in cells if cell.get("vertex") == "1"]
    edges = [cell for cell in cells if cell.get("edge") == "1"]
    swimlanes = [cell for cell in vertices if "swimlane" in (cell.get("style") or "")]
    assert len(swimlanes) == len(LANES) * 2
    assert len(edges) == len(EDGES)
    node_cells = [cell for cell in vertices if cell.get("id") in {node.nid for node in NODES}]
    assert len(node_cells) == len(NODES)
    for cell in edges:
        assert cell.get("source") in {node.nid for node in NODES}
        assert cell.get("target") in {node.nid for node in NODES}


def test_render_outputs_three_formats(tmp_path):
    paths = render.save(tmp_path)
    assert set(paths) == {"svg", "png", "pdf"}
    for target in paths.values():
        assert target.exists()
        assert target.stat().st_size > 20000


def test_svg_contains_gid_for_every_node(tmp_path):
    paths = render.save(tmp_path)
    svg = paths["svg"].read_text(encoding="utf-8")
    for node in NODES:
        assert "n_" + node.nid in svg, node.nid
    for lane in LANES:
        assert "lane-1-" + lane.key in svg, lane.key
        assert "lane-2-" + lane.key in svg, lane.key


def test_step_doc_lists_all_nodes():
    text = export_docs.steps_doc()
    for node in NODES:
        assert "| " + node.nid + " |" in text, node.nid
    assert text.count("| 编号 |") == 7


def test_roles_doc_lists_seven_roles_and_seven_stages():
    text = export_docs.roles_doc()
    assert text.count("## 一、角色（泳道）") == 1
    for lane in LANES:
        assert lane.name in text
    assert "A6 转化与回收" in text


def test_states_doc_lists_ten_states():
    text = export_docs.states_doc()
    for state in STATES:
        assert "| " + state.key + " " + state.name in text
    assert text.count(chr(10)) > 12


def test_metrics_doc_lists_twelve_metrics_with_values():
    text = export_docs.metrics_doc()
    for index in range(1, 13):
        assert "| F" + str(index) + " |" in text
    assert "74.8%" in text
    assert "83.3%" in text
    # 非比率指标按单位显示，不能乘 100 变成 300.0% / 2383.3%
    assert "3.0 期/月" in text
    assert "23.8 条/期" in text


def test_verification_doc_lists_commands():
    text = export_docs.verification_doc()
    assert "python scripts/check_model.py" in text
    assert "python -m pytest -q" in text
