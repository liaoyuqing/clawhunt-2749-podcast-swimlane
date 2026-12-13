"""列出 diagram/ 与 docs/ 下的制品、字节数与图像尺寸，便于核对交付清单。"""

import pathlib
import re
import struct


def png_size(path: pathlib.Path):
    """只读 PNG 的 IHDR，取出宽高，不依赖 Pillow。"""
    head = path.read_bytes()[:24]
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    wid, hei = struct.unpack(">II", head[16:24])
    return wid, hei


def svg_size(path: pathlib.Path):
    text = path.read_text(encoding="utf-8")[:400]
    match = re.search(r'width="([0-9.]+)pt"\s+height="([0-9.]+)pt"', text)
    if not match:
        return None
    return round(float(match.group(1))), round(float(match.group(2)))


def main() -> None:
    for folder in ("diagram", "docs"):
        for path in sorted(pathlib.Path(folder).glob("*")):
            print(folder + "/" + path.name, path.stat().st_size)
    mmd = pathlib.Path("diagram/podcast-swimlane.mmd")
    print("mmd lines", len(mmd.read_text(encoding="utf-8").splitlines()))
    png = png_size(pathlib.Path("diagram/podcast-swimlane.png"))
    if png:
        print("png pixels", str(png[0]) + "x" + str(png[1]))
    svg = svg_size(pathlib.Path("diagram/podcast-swimlane.svg"))
    if svg:
        print("svg points", str(svg[0]) + "x" + str(svg[1]))


if __name__ == "__main__":
    main()
