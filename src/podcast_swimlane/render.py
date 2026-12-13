"""按模型坐标渲染泳道图，输出 SVG / PNG / PDF（matplotlib，无需浏览器与 mmdc）。"""

from __future__ import annotations

import textwrap
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, PathPatch, Polygon, Rectangle

plt.rcParams["font.sans-serif"] = [
    "Microsoft YaHei",
    "SimHei",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "DejaVu Sans",
]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["pdf.fonttype"] = 42
warnings.filterwarnings("ignore", message=".*MERG NOT subset.*")
from matplotlib.path import Path as MplPath

from .model import EDGES, FOOTER, LANES, NODE_BY_ID, NODES, STAGES, SUBTITLE, TITLE, VERSION

COLW = 1.42
LANE_H = 1.06
HEADER_W = 2.30
BOX_W = 1.06
BOX_H = 0.66
TOP = 1.55
BAND_GAP = 1.32
MAX_COL = max(node.col for node in NODES)
DPI = 110

LANE_STYLE = {
    "M": ("#FFF3E0", "#C77700"),
    "O": ("#E8F5E9", "#2E7D32"),
    "S": ("#F3E5F5", "#6A1B9A"),
    "G": ("#FCE4EC", "#AD1457"),
    "A": ("#E0F2F1", "#00695C"),
    "I": ("#FFFDE7", "#F9A825"),
    "P": ("#ECEFF1", "#455A64"),
}

STAGE_FILL = ("#E3F2FD", "#E8EAF6", "#E0F7FA", "#F1F8E9", "#FFF8E1", "#FCE4EC", "#EFEBE9")

BAND_TITLE = {
    1: "阶段带 A：选题 → 邀约授权 → 录制后期 → AI 草稿（A0 至 A3）",
    2: "阶段带 B：校对送审 → 发布 → 转化 → 定时回收（A4 至 A6）",
}

SIZE = {
    "task": (BOX_W, BOX_H),
    "queue": (BOX_W, BOX_H + 0.04),
    "timer": (BOX_W, BOX_H),
    "subprocess": (BOX_W, BOX_H + 0.04),
    "note": (BOX_W, BOX_H),
    "gateway": (BOX_W + 0.30, BOX_H + 0.26),
    "start": (1.00, 0.52),
    "end": (1.00, 0.52),
}

KIND_COLOR = {
    "flow": "#37474F",
    "back": "#B71C1C",
    "bypass": "#00695C",
    "timer": "#6D4C41",
    "note": "#D84315",
}

KIND_DASH = {
    "flow": None,
    "back": (0, (3, 2)),
    "bypass": (0, (4, 2)),
    "timer": (0, (2, 2)),
    "note": (0, (2, 2)),
}


def lane_index(key: str) -> int:
    return [lane.key for lane in LANES].index(key)


def band_top(band: int) -> float:
    if band == 1:
        return TOP
    return TOP + len(LANES) * LANE_H + BAND_GAP


def lane_top(band: int, index: int) -> float:
    return band_top(band) + index * LANE_H


def geometry() -> dict:
    geo = {}
    for node in NODES:
        width, height = SIZE.get(node.kind, (BOX_W, BOX_H))
        cx = HEADER_W + (node.col + 0.5) * COLW
        cy = lane_top(node.band, lane_index(node.lane)) + LANE_H / 2
        geo[node.nid] = (cx - width / 2, cy - height / 2, cx + width / 2, cy + height / 2)
    return geo


def figure_width() -> float:
    # 最右一列也要完整落在画布内，否则 I2 等末列节点会被 xlim 裁掉
    return HEADER_W + (MAX_COL + 1) * COLW + 0.20


def figure_height() -> float:
    return band_top(2) + len(LANES) * LANE_H + 1.90


def _wrap(text: str, width: int) -> str:
    return textwrap.fill(text, width=width, break_long_words=True)


def _draw_lanes(ax):
    width = figure_width()
    for band in (1, 2):
        for index, lane in enumerate(LANES):
            y0 = lane_top(band, index)
            body = "#F9FBFD" if index % 2 == 0 else "#EDF1F6"
            rect = Rectangle((HEADER_W, y0), width - HEADER_W, LANE_H, facecolor=body,
                             edgecolor="#CBD5DF", lw=0.6, zorder=1)
            rect.set_gid("lane-" + str(band) + "-" + lane.key)
            ax.add_patch(rect)
            head = Rectangle((0, y0), HEADER_W, LANE_H, facecolor="#1F3A5F",
                             edgecolor="#16304F", lw=0.8, zorder=2)
            ax.add_patch(head)
            ax.text(HEADER_W / 2, y0 + 0.34, _wrap(lane.name, 11), ha="center", va="center",
                    fontsize=6.6, color="#FFFFFF", fontweight="bold", zorder=4, linespacing=1.25)
            ax.text(HEADER_W / 2, y0 + 0.78, _wrap(lane.duty, 19), ha="center", va="center",
                    fontsize=4.9, color="#C9D8EA", zorder=4, linespacing=1.2)
    for band in (1, 2):
        ytop = band_top(band)
        ax.text(0.04, ytop - 0.72, BAND_TITLE[band], ha="left", va="center",
                fontsize=9.2, color="#102A43", fontweight="bold", zorder=4)
    for stage in STAGES:
        x0 = HEADER_W + stage.col_from * COLW
        x1 = HEADER_W + (stage.col_to + 1) * COLW
        y = band_top(stage.band) - 0.42
        fill = STAGE_FILL[(STAGES.index(stage)) % len(STAGE_FILL)]
        strip = Rectangle((x0 + 0.02, y), x1 - x0 - 0.04, 0.26, facecolor=fill,
                          edgecolor="#9FB3C8", lw=0.6, zorder=2)
        ax.add_patch(strip)
        ax.text((x0 + x1) / 2, y + 0.13, stage.key + " " + stage.name, ha="center", va="center",
                fontsize=5.7, color="#243B53", zorder=4)


def _box(ax, node, box, fill, stroke):
    x0, y0, x1, y1 = box
    if node.kind == "gateway":
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        diamond = Polygon([[cx, y0], [x1, cy], [cx, y1], [x0, cy]], closed=True,
                          facecolor="#FFF59D", edgecolor="#F57F17", lw=1.4, zorder=5, joinstyle="miter")
        diamond.set_gid("n_" + node.nid)
        ax.add_patch(diamond)
        patch = diamond
    elif node.kind == "start":
        patch = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.22",
                               facecolor="#C8E6C9", edgecolor="#2E7D32", lw=1.3, zorder=5)
        patch.set_gid("n_" + node.nid)
        ax.add_patch(patch)
    elif node.kind == "end":
        patch = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.22",
                               facecolor="#FFCDD2", edgecolor="#C62828", lw=1.5, zorder=5)
        patch.set_gid("n_" + node.nid)
        ax.add_patch(patch)
    elif node.kind == "subprocess":
        outer = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.05",
                               facecolor="#E1F5FE", edgecolor="#0277BD", lw=1.3, zorder=5)
        outer.set_gid("n_" + node.nid)
        ax.add_patch(outer)
        patch = outer
        ax.add_patch(Rectangle((x0 + 0.06, y0 + 0.05), x1 - x0 - 0.12, y1 - y0 - 0.10,
                               fill=False, edgecolor="#0277BD", lw=0.9, zorder=5))
    elif node.kind == "timer":
        patch = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.08",
                               facecolor="#EFEBE9", edgecolor="#6D4C41", lw=1.1,
                               linestyle=(0, (4, 3)), zorder=5)
        patch.set_gid("n_" + node.nid)
        ax.add_patch(patch)
        clock = Circle((x0 + 0.12, y0 + 0.12), 0.055, facecolor="#FFFFFF", edgecolor="#6D4C41",
                       lw=0.8, zorder=6)
        ax.add_patch(clock)
        ax.plot([x0 + 0.12, x0 + 0.12], [y0 + 0.12, y0 + 0.155], color="#6D4C41", lw=0.7, zorder=7)
        ax.plot([x0 + 0.12, x0 + 0.155], [y0 + 0.12, y0 + 0.12], color="#6D4C41", lw=0.7, zorder=7)
    elif node.kind == "queue":
        patch = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.03",
                               facecolor="#FFE0B2", edgecolor="#D84315", lw=1.6, zorder=5)
        patch.set_gid("n_" + node.nid)
        ax.add_patch(patch)
        for offset in (0.07, 0.11, 0.15):
            ax.plot([x0 + offset, x0 + offset], [y0 + 0.06, y1 - 0.06], color="#D84315", lw=0.9, zorder=6)
    elif node.kind == "note":
        fold = 0.12
        verts = [(x0, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1), (x0, y1), (x0, y0)]
        patch = Polygon(verts, closed=True, facecolor="#FFFDE7", edgecolor="#D84315",
                        lw=1.2, linestyle=(0, (3, 2)), zorder=5)
        patch.set_gid("n_" + node.nid)
        ax.add_patch(patch)
        ax.plot([x1 - fold, x1 - fold, x1], [y0, y0 + fold, y0 + fold], color="#D84315", lw=1.0, zorder=6)
    else:
        patch = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.07",
                               facecolor=fill, edgecolor=stroke, lw=1.2, zorder=5)
        patch.set_gid("n_" + node.nid)
        ax.add_patch(patch)
    return patch


def _draw_node(ax, node, geo):
    box = geo[node.nid]
    fill, stroke = LANE_STYLE[node.lane]
    _box(ax, node, box, fill, stroke)
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    text, fontsize = _fit_text(node)
    color = "#102A43"
    if node.kind == "gateway":
        color = "#3E2723"
    elif node.kind in ("queue", "note"):
        color = "#5D1A00"
    ax.text(cx + (0.04 if node.kind == "queue" else 0), cy, text, ha="center", va="center",
            fontsize=fontsize, color=color, zorder=7, linespacing=1.24)




WRAP_LIMIT = {
    "gateway": 7,
    "start": 9,
    "end": 9,
    "note": 10,
    "queue": 10,
    "timer": 10,
    "subprocess": 10,
}


def _fit_text(node):
    limit = WRAP_LIMIT.get(node.kind, 10)
    out = []
    for raw in node.title.split(chr(10)):
        if not raw:
            continue
        out.extend(textwrap.wrap(raw, limit, break_long_words=True) or [raw])
    count = len(out)
    if node.kind == "gateway":
        size = 5.4 if count <= 3 else 5.2 if count == 4 else 4.9
    elif node.kind in ("start", "end"):
        size = 5.4 if count <= 2 else 5.0
    elif count <= 3:
        size = 6.0
    elif count == 4:
        size = 5.5
    else:
        size = 5.0
    return chr(10).join(out), size

def _anchors(sn, dn, sbox, dbox):
    scy = (sbox[1] + sbox[3]) / 2
    dcy = (dbox[1] + dbox[3]) / 2
    scx = (sbox[0] + sbox[2]) / 2
    dcx = (dbox[0] + dbox[2]) / 2
    if dn.col > sn.col:
        return (sbox[2], scy), (dbox[0], dcy)
    if dn.col < sn.col:
        return (sbox[0], scy), (dbox[2], dcy)
    if dcy > scy:
        return (scx, sbox[3]), (dcx, dbox[1])
    return (scx, sbox[1]), (dcx, dbox[3])


def _safe_x(sn, dn, p0, p1, geo) -> float:
    lo, hi = min(p0[0], p1[0]), max(p0[0], p1[0])
    y0, y1 = min(p0[1], p1[1]), max(p0[1], p1[1])
    mid = (p0[0] + p1[0]) / 2
    candidates = [mid, p1[0] - 0.34, p0[0] + 0.34, mid - 0.5, mid + 0.5, mid - 0.9, mid + 0.9]
    for x in candidates:
        if x <= lo + 0.06 or x >= hi - 0.06:
            continue
        clear = True
        for nid, box in geo.items():
            if nid in (sn.nid, dn.nid):
                continue
            if box[0] - 0.05 <= x <= box[2] + 0.05 and not (box[3] < y0 - 0.03 or box[1] > y1 + 0.03):
                clear = False
                break
        if clear:
            return x
    return mid


def _route(sn, dn, p0, p1, bump: float, geo=None):
    if sn.col == dn.col:
        return [p0, p1], 0.0
    if abs(p1[1] - p0[1]) > 0.05:
        xm = _safe_x(sn, dn, p0, p1, geo) if geo else (p0[0] + p1[0]) / 2
        return [p0, (xm, p0[1]), (xm, p1[1]), p1], 1.0
    if sn.lane == dn.lane and abs(p1[0] - p0[0]) > 1.2:
        yo = min(p0[1], p1[1]) - 0.40 - bump
        return [p0, (p0[0], yo), (p1[0], yo), p1], 2.0
    return [p0, p1], 0.0


def _label(sn, dn, p0, p1, mode, verts):
    if not sn or not dn:
        return None
    if mode == 1.0:
        return ((p0[0] + p1[0]) / 2 + 0.11, p0[1] + (p1[1] - p0[1]) * 0.30, 90)
    if mode == 2.0:
        return ((p0[0] + p1[0]) / 2, verts[1][1] - 0.10, 0)
    if abs(p1[0] - p0[0]) > 1.2:
        return ((p0[0] + p1[0]) / 2, p0[1] - 0.16, 0)
    return ((p0[0] + p1[0]) / 2, p0[1] - 0.115, 0)


def _draw_edges(ax, geo):
    bump_counter = {}
    for edge in EDGES:
        sn = NODE_BY_ID[edge.src]
        dn = NODE_BY_ID[edge.dst]
        p0, p1 = _anchors(sn, dn, geo[edge.src], geo[edge.dst])
        key = (sn.band, sn.lane)
        bump = bump_counter.get(key, 0) * 0.075
        verts, mode = _route(sn, dn, p0, p1, bump, geo)
        if mode == 2.0:
            bump_counter[key] = bump_counter.get(key, 0) + 1
        else:
            bump_counter[key] = 0
        codes = [MplPath.MOVETO] + [MplPath.LINETO] * (len(verts) - 1)
        color = KIND_COLOR.get(edge.kind, "#37474F")
        dash = KIND_DASH.get(edge.kind)
        patch = FancyArrowPatch(path=MplPath(verts, codes), arrowstyle="-|>", mutation_scale=6.5,
                                lw=1.0 if edge.kind == "flow" else 0.9, color=color,
                                linestyle=dash, zorder=3, shrinkA=1, shrinkB=1)
        patch.set_gid("e_" + edge.src + "_" + edge.dst)
        ax.add_patch(patch)
        if edge.label and edge.kind != "note":
            spot = _label(sn, dn, p0, p1, mode, verts)
            if spot:
                lx, ly, rot = spot
                ax.text(lx, ly, edge.label, ha="center", va="center", rotation=rot,
                        fontsize=5.0, color=color, zorder=8,
                        bbox=dict(boxstyle="round,pad=0.12", facecolor="#FFFFFF", edgecolor="none", alpha=0.92))


def _draw_legend(ax):
    width = figure_width()
    y = band_top(2) + len(LANES) * LANE_H + 0.42
    ax.text(0.04, y - 0.12, "图例", fontsize=7.2, color="#102A43", fontweight="bold", ha="left", va="center")
    items = [
        ("task", "步骤"),
        ("gateway", "排他网关"),
        ("queue", "复核队列"),
        ("timer", "定时事件"),
        ("subprocess", "子流程"),
        ("start", "起点／终点"),
        ("note", "红线标注"),
    ]
    x = 0.70
    for kind, label in items:
        w, h = 0.52, 0.24
        if kind in ("gateway",):
            ax.add_patch(Polygon([[x, y - h / 2], [x + w, y], [x, y + h / 2], [x + w / 2, y]],
                                 closed=True, facecolor="#FFF59D", edgecolor="#F57F17", lw=1.0, zorder=5))
        elif kind == "start":
            ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.10",
                                        facecolor="#C8E6C9", edgecolor="#2E7D32", lw=1.0, zorder=5))
        elif kind == "subprocess":
            ax.add_patch(Rectangle((x, y - h / 2), w, h, facecolor="#E1F5FE", edgecolor="#0277BD", lw=1.0, zorder=5))
            ax.add_patch(Rectangle((x + 0.04, y - h / 2 + 0.03), w - 0.08, h - 0.06, fill=False,
                                   edgecolor="#0277BD", lw=0.6, zorder=5))
        elif kind == "timer":
            ax.add_patch(Rectangle((x, y - h / 2), w, h, facecolor="#EFEBE9", edgecolor="#6D4C41",
                                   lw=1.0, linestyle=(0, (3, 2)), zorder=5))
        elif kind == "queue":
            ax.add_patch(Rectangle((x, y - h / 2), w, h, facecolor="#FFE0B2", edgecolor="#D84315", lw=1.2, zorder=5))
            for offset in (0.05, 0.08):
                ax.plot([x + offset, x + offset], [y - h / 2 + 0.03, y + h / 2 - 0.03], color="#D84315", lw=0.7, zorder=6)
        elif kind == "note":
            ax.add_patch(Rectangle((x, y - h / 2), w, h, facecolor="#FFFDE7", edgecolor="#D84315",
                                   lw=1.0, linestyle=(0, (2, 2)), zorder=5))
        else:
            ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.04",
                                        facecolor="#E3F0FF", edgecolor="#2E6DA4", lw=1.0, zorder=5))
        ax.text(x + w + 0.10, y, label, ha="left", va="center", fontsize=5.8, color="#243B53")
        x += w + 0.62
    notes = [
        "分支规则：A1 立项 → M1；A1 搁置 → P1（回池，须记录原因与重评月份）｜G3 同意且不涉及对外表述 → P3；",
        "　　　　　G3 同意但涉及对外表述 → A2 终审 → P3；G3 要求修改 → M4 退回校对",
        "定时事件：O4 已发布后由平台定时器触发 O7（T+7 天）与 O8（T+30 天），O8 归档后到终点，不依赖人工点击",
        "红线：AI 四类草稿只进 P2 复核队列，不得直接对外发送；本流程不做金额计算，AI 不计算任何金额",
    ]
    ny = y + 0.34
    for line in notes:
        ax.text(0.04, ny, line, ha="left", va="center", fontsize=5.7, color="#33475B")
        ny += 0.22
    ax.text(0.04, ny + 0.10, FOOTER, ha="left", va="top", fontsize=5.4, color="#52667A", wrap=True)


def build():
    width = figure_width()
    height = figure_height()
    fig = plt.figure(figsize=(width, height), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.set_axis_off()
    ax.set_aspect("equal")
    ax.text(0.04, 0.34, TITLE + "（" + VERSION + "）", ha="left", va="center", fontsize=14.0,
            color="#102A43", fontweight="bold")
    ax.text(0.04, 0.62, SUBTITLE, ha="left", va="center", fontsize=7.4, color="#52667A")
    _draw_lanes(ax)
    geo = geometry()
    _draw_edges(ax, geo)
    for node in NODES:
        _draw_node(ax, node, geo)
    _draw_legend(ax)
    return fig


def save(out_dir, basename: str = "podcast-swimlane") -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    fig = build()
    paths = {}
    for suffix, fmt in ((".svg", "svg"), (".png", "png"), (".pdf", "pdf")):
        target = out / (basename + suffix)
        fig.savefig(target, format=fmt, bbox_inches="tight", pad_inches=0.10, facecolor="#FFFFFF")
        paths[fmt] = target
    plt.close(fig)
    return paths


if __name__ == "__main__":
    result = save(Path(__file__).resolve().parents[2] / "diagram")
    for key, value in result.items():
        print(key, value.name)
