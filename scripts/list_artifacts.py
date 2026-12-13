"""列出 diagram/ 与 docs/ 下的制品及字节数，便于核对交付清单。"""

import pathlib


def main() -> None:
    for folder in ("diagram", "docs"):
        for path in sorted(pathlib.Path(folder).glob("*")):
            print(folder + "/" + path.name, path.stat().st_size)
    mmd = pathlib.Path("diagram/podcast-swimlane.mmd")
    print("mmd lines", len(mmd.read_text(encoding="utf-8").splitlines()))


if __name__ == "__main__":
    main()
