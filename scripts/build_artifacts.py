"""一次性生成全部交付制品：Mermaid、drawio、SVG/PNG/PDF、文档表格。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from podcast_swimlane import emit_drawio, emit_mermaid, export_docs, render  # noqa: E402


def main() -> int:
    diagram = ROOT / "diagram"
    diagram.mkdir(parents=True, exist_ok=True)
    mermaid_path = diagram / "podcast-swimlane.mmd"
    drawio_path = diagram / "podcast-swimlane.drawio"
    emit_mermaid.write(mermaid_path)
    emit_drawio.write(drawio_path)
    print("mermaid:", mermaid_path.name, mermaid_path.stat().st_size, "bytes")
    print("drawio:", drawio_path.name, drawio_path.stat().st_size, "bytes")
    paths = render.save(diagram)
    for fmt in ("svg", "png", "pdf"):
        target = paths[fmt]
        print(fmt + ":", target.name, target.stat().st_size, "bytes")
    written = export_docs.write(ROOT / "docs")
    for item in written:
        print("doc:", item.name, item.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
