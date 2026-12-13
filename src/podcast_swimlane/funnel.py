"""转化漏斗指标计算：把 docs/05 里的公式对虚构样本跑一遍，证明口径可执行。

输入 data/funnel_fixture.json（全部虚构），输出 F1 至 F12 的分子、分母与值。
只做计数与比率；本模块不定义任何金额字段（AI 不计算任何金额）。
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "data" / "funnel_fixture.json"

MONEY_KEYS = {"amount", "price", "money", "cost", "fee", "cny", "usd", "金额", "单价", "总价"}


def load(path: Path | None = None) -> dict:
    target = Path(path) if path else FIXTURE
    with target.open(encoding="utf-8") as handle:
        return json.load(handle)


def _rate(numerator: float, denominator: float):
    if not denominator:
        return None
    return round(numerator / denominator, 4)


def check_no_money(payload) -> None:
    """递归检查样本里没有金额字段，避免把金额混进漏斗。"""
    if isinstance(payload, dict):
        for key, value in payload.items():
            if key in MONEY_KEYS:
                raise ValueError("样本含金额字段：" + key)
            check_no_money(value)
    elif isinstance(payload, list):
        for item in payload:
            check_no_money(item)


def compute(payload: dict) -> dict:
    check_no_money(payload.get("episodes", []))
    episodes = payload["episodes"]
    published = len(episodes)
    months = max(int(item.get("published_month", 1)) for item in episodes) if episodes else 0
    audio = sum(item.get("audio_plays", 0) for item in episodes)
    site = sum(item.get("site_uv", 0) for item in episodes)
    wechat = sum(item.get("wechat_reads", 0) for item in episodes)
    submits = sum(item.get("form_submits", 0) for item in episodes)
    valid = sum(item.get("valid_submits", 0) for item in episodes)
    leads = sum(item.get("leads", 0) for item in episodes)
    receptions = sum(item.get("receptions", 0) for item in episodes)
    first_pass = sum(item.get("ai_draft_first_pass", 0) for item in episodes)
    authorized = sum(item.get("authorized", 0) for item in episodes)
    archived = sum(item.get("transcript_archived", 0) for item in episodes)

    return {
        "F1": {"name": "节目产能", "num": published, "den": months, "value": _rate(published, months), "unit": "期/月"},
        "F2": {"name": "听众触达量", "num": audio + site + wechat, "den": None, "value": audio + site + wechat, "unit": "次"},
        "F3": {"name": "节目页访问量", "num": site, "den": None, "value": site, "unit": "UV"},
        "F4": {"name": "留资提交数", "num": submits, "den": None, "value": submits, "unit": "条"},
        "F5": {"name": "有效留资率", "num": valid, "den": submits, "value": _rate(valid, submits), "unit": "比率"},
        "F6": {"name": "线索产出数", "num": leads, "den": None, "value": leads, "unit": "条"},
        "F7": {"name": "留资转线索率", "num": leads, "den": submits, "value": _rate(leads, submits), "unit": "比率"},
        "F8": {"name": "线索转接待率", "num": receptions, "den": leads, "value": _rate(receptions, leads), "unit": "比率"},
        "F9": {"name": "单期平均留资", "num": submits, "den": published, "value": _rate(submits, published), "unit": "条/期"},
        "F10": {"name": "AI 草稿一次通过率", "num": first_pass, "den": published, "value": _rate(first_pass, published), "unit": "比率"},
        "F11": {"name": "授权齐备率", "num": authorized, "den": published, "value": _rate(authorized, published), "unit": "比率"},
        "F12": {"name": "文字稿入库率", "num": archived, "den": published, "value": _rate(archived, published), "unit": "比率"},
    }


def report_lines(payload: dict | None = None) -> list:
    payload = payload or load()
    result = compute(payload)
    lines = []
    for mid in sorted(result, key=lambda key: int(key[1:])):
        item = result[mid]
        num = item["num"]
        den = item["den"]
        value = item["value"]
        if den is None:
            lines.append(mid + " | " + item["name"] + " | value=" + str(value) + " " + item["unit"])
        else:
            if item["unit"] == "比率":
                shown = "" if value is None else format(value * 100, ".1f") + "%"
            else:
                shown = "" if value is None else format(value, ".1f") + " " + item["unit"]
            lines.append(mid + " | " + item["name"] + " | " + str(num) + "/" + str(den) + " = " + shown)
    return lines


if __name__ == "__main__":
    for line in report_lines():
        print(line)
