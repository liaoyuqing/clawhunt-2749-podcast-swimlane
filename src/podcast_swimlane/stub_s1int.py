"""S1-INT（调研与访谈工具）接口桩。

本单依赖 S1-INT，但该工具尚未交付，因此按统一技术约定先用接口桩先行：
fetch_interview_notes() 返回结构固定的虚构访谈纪要，后续联调时只替换实现，
调用方（选题来源采集、修订来源标注）不需要改动。对接点写在 README 的「依赖与接口桩」一节。
"""

from __future__ import annotations

STUB_NOTICE = "接口桩：S1-INT 未交付前返回内置虚构样例，联调时替换 fetch_interview_notes 的实现"

_SAMPLE = {
    "EP-001": {
        "episode_id": "EP-001",
        "captured_by": "会员经理（示例账号）",
        "source": "S1-INT 访谈纪要（虚构样例）",
        "notes": [
            {"topic": "选题来源", "excerpt": "会员在活动中提出希望了解柔性产线的改造节奏", "tag": "会员需求"},
            {"topic": "嘉宾顾虑", "excerpt": "嘉宾希望不出现具体客户名称与产能数字", "tag": "敏感信息"},
        ],
    },
    "EP-004": {
        "episode_id": "EP-004",
        "captured_by": "会员经理（示例账号）",
        "source": "S1-INT 访谈纪要（虚构样例）",
        "notes": [
            {"topic": "选题来源", "excerpt": "会员企业在季度沟通中提到课程交付标准化难题", "tag": "会员企业故事"},
        ],
    },
}


def fetch_interview_notes(episode_id: str) -> dict:
    """返回某期节目的访谈纪要；没有记录时返回空纪要而不是报错。"""
    record = _SAMPLE.get(episode_id)
    if record is None:
        return {"episode_id": episode_id, "source": "S1-INT 接口桩", "notes": [], "stub": True}
    payload = dict(record)
    payload["stub"] = True
    payload["notice"] = STUB_NOTICE
    return payload


def revision_hint(episode_id: str) -> str:
    """把纪要转成一条可写进修订登记表的修订来源说明。"""
    payload = fetch_interview_notes(episode_id)
    if not payload["notes"]:
        return "无纪要可回填，按初版执行"
    topics = "、".join(sorted({note["topic"] for note in payload["notes"]}))
    return "修订来源：" + payload["source"] + "（" + payload["episode_id"] + "，涉及 " + topics + "）"
