# 复现命令与预期输出

全部命令在仓库根目录执行；解释器为 CPython 3.11，依赖见 requirements.txt。

| 命令 | 作用 | 预期输出 |
|---|---|---|
| `python scripts/check_model.py` | 模型规模与自检 | problems: 0，退出码 0 |
| `python scripts/build_artifacts.py` | 生成 Mermaid、drawio、SVG/PNG/PDF 与文档表格 | 逐行打印文件名与字节数 |
| `python -m pytest -q` | 模型、制品、指标一致性测试 | 全部通过，无 failed |
| `python src/podcast_swimlane/funnel.py data/funnel_fixture.json` | 漏斗指标计算 | F1 至 F12 一行一项 |

Mermaid 源文件本次未用 mmdc 渲染（本机 mmdc 缺 Chrome），结构以 SVG/PNG/PDF 为准，说明见 README。
