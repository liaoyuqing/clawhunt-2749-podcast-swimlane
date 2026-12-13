"""把模型导出为 Mermaid 源文件（flowchart LR + 每条泳道一个 subgraph）。"""

from __future__ import annotations

from .model import EDGES, LANES, NODES, SUBTITLE, TITLE, VERSION

HEADER_NOTE = (
    "%% 由 src/podcast_swimlane/emit_mermaid.py 从 model.py 生成，请勿手改",
    "%% 本图与 diagram/podcast-swimlane.drawio、SVG/PNG/PDF 共用同一模型；",
    "%% Mermaid 自动布局不分阶段带，逐格排布请见 PNG/SVG/PDF",
)

LANE_CLASS = {
    "M": "content",
    "O": "ops",
    "S": "member",
    "G": "guest",
    "A": "mgmt",
    "I": "ai",
    "P": "platform",
}

KIND_CLASS = {
    "gateway": "gateway",
    "queue": "queue",
    "timer": "timer",
    "subprocess": "sub",
    "start": "startend",
    "end": "startend",
    "note": "note",
}

CLASS_DEFS = (
    "classDef content fill:#FFF3E0,stroke:#C77700,color:#102A43",
    "classDef ops fill:#E8F5E9,stroke:#2E7D32,color:#102A43",
    "classDef member fill:#F3E5F5,stroke:#6A1B9A,color:#102A43",
    "classDef guest fill:#FCE4EC,stroke:#AD1457,color:#102A43",
    "classDef mgmt fill:#E0F2F1,stroke:#00695C,color:#102A43",
    "classDef ai fill:#FFFDE7,stroke:#F9A825,color:#102A43",
    "classDef platform fill:#ECEFF1,stroke:#455A64,color:#102A43",
    "classDef gateway fill:#FFF59D,stroke:#F57F17,color:#3E2723,stroke-width:2px",
    "classDef queue fill:#FFE0B2,stroke:#D84315,color:#3E2723,stroke-width:2px",
    "classDef timer fill:#EFEBE9,stroke:#6D4C41,color:#3E2723,stroke-dasharray:4 3",
    "classDef sub fill:#E1F5FE,stroke:#0277BD,color:#012A4A,stroke-width:2px",
    "classDef startend fill:#C8E6C9,stroke:#2E7D32,color:#102A43",
    "classDef note fill:#FFFDE7,stroke:#D84315,color:#3E2723,stroke-dasharray:2 2",
)


def _label(node) -> str:
    return node.title.replace(chr(10), "<br/>")


def _declare(node) -> str:
    label = _label(node)
    if node.kind == "gateway":
        return "    " + node.nid + "{\"" + label + "\"}"
    if node.kind == "subprocess":
        return "    " + node.nid + "[[\"" + label + "\"]]"
    if node.kind == "timer":
        return "    " + node.nid + "([\"" + label + "\"])"
    if node.kind == "start":
        return "    " + node.nid + "((\"" + label + "\"))"
    if node.kind == "end":
        return "    " + node.nid + "(((\"" + label + "\")))"
    return "    " + node.nid + "(\"" + label + "\")"


def _class_line(node) -> str:
    name = KIND_CLASS.get(node.kind) or LANE_CLASS[node.lane]
    return "class " + node.nid + " " + name


def _edge(edge) -> str:
    arrow = "-.->" if edge.kind in ("back", "bypass", "timer", "note") else "-->"
    if edge.label:
        return "  " + edge.src + " " + arrow + "|" + edge.label.replace("|", "/") + "| " + edge.dst
    return "  " + edge.src + " " + arrow + " " + edge.dst


def render() -> str:
    lines = []
    lines.extend(HEADER_NOTE)
    lines.append("flowchart LR")
    lines.append("  %% " + TITLE + "（" + VERSION + "）")
    lines.append("  %% " + SUBTITLE)
    for lane in LANES:
        members = [node for node in NODES if node.lane == lane.key]
        lines.append("")
        lines.append("  subgraph LANE_" + lane.key + "[\" " + lane.name + " \"]")
        lines.append("    direction TB")
        for node in members:
            lines.append(_declare(node))
        lines.append("  end")
    lines.append("")
    for edge in EDGES:
        lines.append(_edge(edge))
    lines.append("")
    lines.extend(CLASS_DEFS)
    for node in NODES:
        lines.append(_class_line(node))
    lines.append("")
    return chr(10).join(lines)


def write(path) -> str:
    text = render()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return text
