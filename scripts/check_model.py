"""打印模型规模与自检结果；发现问题时退出码非 0。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from podcast_swimlane import model  # noqa: E402


def main() -> int:
    steps = [node for node in model.NODES if node.kind in model.STEP_KINDS]
    print("lanes:", len({node.lane for node in model.NODES}))
    print("nodes:", len(model.NODES))
    print("steps:", len(steps))
    print("gateways:", len([node for node in model.NODES if node.kind == "gateway"]))
    print("edges:", len(model.EDGES))
    print("states:", len(model.STATES))
    print("metrics:", len(model.METRICS))
    found = model.problems()
    print("problems:", len(found))
    for item in found:
        print("  -", item)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
