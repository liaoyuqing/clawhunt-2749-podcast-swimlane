"""把模型导出为 drawio（mxfile + 14 条泳道 + 节点 + 连线）纯文本，可在 draw.io 打开继续编辑。"""

from __future__ import annotations

from .model import EDGES, FOOTER, LANES, NODES, SUBTITLE, TITLE, VERSION

HEADER = 190
COL = 150
BOX_W = 120
BOX_H = 70
LANE_H = 130
BAND_GAP = 90
TOP = 80
MAX_COL = 15
PAGE_W = HEADER + MAX_COL * COL + 40

LANE_EDGE = {
    "M": ("#FFF3E0", "#C77700"),
    "O": ("#E8F5E9", "#2E7D32"),
    "S": ("#F3E5F5", "#6A1B9A"),
    "G": ("#FCE4EC", "#AD1457"),
    "A": ("#E0F2F1", "#00695C"),
    "I": ("#FFFDE7", "#F9A825"),
    "P": ("#ECEFF1", "#455A64"),
}

BAND_TITLE = {
    1: "阶段带 A：选题 → 邀约授权 → 录制后期 → AI 草稿（A0 至 A3）",
    2: "阶段带 B：校对送审 → 发布 → 转化 → 定时回收（A4 至 A6）",
}


def _esc(text: str) -> str:
    out = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return out.replace(chr(10), "&#10;")


def _lane_y(band: int, index: int) -> int:
    return TOP + (band - 1) * (len(LANES) * LANE_H + BAND_GAP) + index * LANE_H


def _node_geometry(node):
    lane_index = [lane.key for lane in LANES].index(node.lane)
    lane_top = _lane_y(node.band, lane_index)
    x = HEADER + node.col * COL + (COL - BOX_W) // 2
    y = lane_top + (LANE_H - BOX_H) // 2
    return x, y


def _style(node) -> str:
    fill, stroke = LANE_EDGE[node.lane]
    common = "whiteSpace=wrap;html=0;fontSize=11;verticalAlign=middle;align=center;"
    if node.kind == "gateway":
        return "rhombus;whiteSpace=wrap;html=0;fontSize=10;fillColor=#FFF59D;strokeColor=#F57F17;strokeWidth=2;"
    if node.kind == "queue":
        return "rounded=0;whiteSpace=wrap;html=0;fontSize=11;fillColor=#FFE0B2;strokeColor=#D84315;strokeWidth=2;"
    if node.kind == "timer":
        return "rounded=1;dashed=1;dashPattern=4 3;whiteSpace=wrap;html=0;fontSize=11;fillColor=#EFEBE9;strokeColor=#6D4C41;"
    if node.kind == "subprocess":
        return "shape=process;whiteSpace=wrap;html=0;fontSize=11;fillColor=#E1F5FE;strokeColor=#0277BD;strokeWidth=2;"
    if node.kind == "start":
        return "ellipse;whiteSpace=wrap;html=0;fontSize=10;fillColor=#C8E6C9;strokeColor=#2E7D32;strokeWidth=2;"
    if node.kind == "end":
        return "ellipse;whiteSpace=wrap;html=0;fontSize=10;fillColor=#FFCDD2;strokeColor=#C62828;strokeWidth=2;"
    if node.kind == "note":
        return "shape=note;whiteSpace=wrap;html=0;fontSize=10;fillColor=#FFFDE7;strokeColor=#D84315;dashed=1;"
    return "rounded=1;arcSize=14;" + common + "fillColor=" + fill + ";strokeColor=" + stroke + ";"


def _edge_style(edge) -> str:
    color = {
        "flow": "#37474F",
        "back": "#B71C1C",
        "bypass": "#00695C",
        "timer": "#6D4C41",
        "note": "#D84315",
    }.get(edge.kind, "#37474F")
    style = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;endArrow=block;endFill=1;"
        "fontSize=9;labelBackgroundColor=#FFFFFF;strokeColor=" + color + ";"
    )
    if edge.kind in ("back", "bypass", "timer", "note"):
        style += "dashed=1;dashPattern=6 3;"
    return style


def render() -> str:
    lines = []
    lines.append("<mxfile host=\"app.diagrams.net\" agent=\"podcast-swimlane\" version=\"24.7.7\" type=\"device\">")
    lines.append("  <diagram id=\"podcast-swimlane\" name=\"播客生产发布与听众转化泳道图\">")
    page_h = TOP + 2 * (len(LANES) * LANE_H) + BAND_GAP + 120
    lines.append(
        "    <mxGraphModel dx=\"1600\" dy=\"900\" grid=\"1\" gridSize=\"10\" guides=\"1\" tooltips=\"1\" "
        "connect=\"1\" arrows=\"1\" fold=\"1\" page=\"1\" pageScale=\"1\" pageWidth=\"" + str(PAGE_W) + "\" "
        "pageHeight=\"" + str(page_h) + "\" math=\"0\" shadow=\"0\">"
    )
    lines.append("      <root>")
    lines.append("        <mxCell id=\"0\" />")
    lines.append("        <mxCell id=\"1\" parent=\"0\" />")
    for band in (1, 2):
        title_y = _lane_y(band, 0) - 55
        lines.append(
            "        <mxCell id=\"band" + str(band) + "\" value=\"" + _esc(BAND_TITLE[band]) + "\" "
            "style=\"text;html=0;align=left;verticalAlign=middle;fontSize=14;fontStyle=1;fontColor=#102A43;\" "
            "vertex=\"1\" parent=\"1\">"
        )
        lines.append(
            "          <mxGeometry x=\"10\" y=\"" + str(title_y) + "\" width=\"" + str(PAGE_W - 20) + "\" height=\"30\" as=\"geometry\" />"
        )
        lines.append("        </mxCell>")
    for band in (1, 2):
        for index, lane in enumerate(LANES):
            fill, stroke = LANE_EDGE[lane.key]
            lane_id = "lane" + str(band) + lane.key
            lines.append(
                "        <mxCell id=\"" + lane_id + "\" value=\"" + _esc(lane.name + chr(10) + lane.duty) + "\" "
                "style=\"swimlane;horizontal=0;startSize=" + str(HEADER) + ";rounded=0;html=0;fontSize=12;fontStyle=1;"
                "collapsible=0;swimlaneFillColor=#FFFFFF;fillColor=#F7F9FC;strokeColor=#9AA7B4;\" "
                "vertex=\"1\" parent=\"1\">"
            )
            lines.append(
                "          <mxGeometry x=\"0\" y=\"" + str(_lane_y(band, index)) + "\" width=\"" + str(PAGE_W) + "\" height=\"" + str(LANE_H) + "\" as=\"geometry\" />"
            )
            lines.append("        </mxCell>")
    for node in NODES:
        x, y = _node_geometry(node)
        lane_index = [lane.key for lane in LANES].index(node.lane)
        lane_top = _lane_y(node.band, lane_index)
        parent = "lane" + str(node.band) + node.lane
        rel_y = y - lane_top
        width = BOX_W
        height = BOX_H
        if node.kind in ("gateway", "start", "end", "note"):
            width = BOX_W + 20
            height = BOX_H + 10
            x = x - 10
            rel_y = rel_y - 5
        lines.append(
            "        <mxCell id=\"" + node.nid + "\" value=\"" + _esc(node.title) + "\" style=\"" + _style(node)
            + "\" vertex=\"1\" parent=\"" + parent + "\">"
        )
        lines.append(
            "          <mxGeometry x=\"" + str(x) + "\" y=\"" + str(rel_y) + "\" width=\"" + str(width)
            + "\" height=\"" + str(height) + "\" as=\"geometry\" />"
        )
        lines.append("        </mxCell>")
    for index, edge in enumerate(EDGES, start=1):
        value = _esc(edge.label) if edge.label else ""
        lines.append(
            "        <mxCell id=\"edge" + str(index) + "\" value=\"" + value + "\" style=\"" + _edge_style(edge)
            + "\" edge=\"1\" parent=\"1\" source=\"" + edge.src + "\" target=\"" + edge.dst + "\">"
        )
        lines.append("          <mxGeometry relative=\"1\" as=\"geometry\" />")
        lines.append("        </mxCell>")
    footer_y = _lane_y(2, len(LANES)) + 8
    lines.append(
        "        <mxCell id=\"footer\" value=\"" + _esc(FOOTER) + "\" style=\"text;html=0;align=left;verticalAlign=top;"
        "fontSize=10;fontColor=#455A64;whiteSpace=wrap;\" vertex=\"1\" parent=\"1\">"
    )
    lines.append(
        "          <mxGeometry x=\"10\" y=\"" + str(footer_y) + "\" width=\"" + str(PAGE_W - 20) + "\" height=\"60\" as=\"geometry\" />"
    )
    lines.append("        </mxCell>")
    lines.append("      </root>")
    lines.append("    </mxGraphModel>")
    lines.append("  </diagram>")
    lines.append("</mxfile>")
    return chr(10).join(lines) + chr(10)


def write(path) -> str:
    text = render()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return text
