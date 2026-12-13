"""转化漏斗指标：定义可执行、口径一致、样本可复算。"""

from __future__ import annotations

import pytest

from podcast_swimlane import funnel


def test_fixture_is_fully_fictional_and_has_no_money():
    payload = funnel.load()
    funnel.check_no_money(payload)
    assert "虚构" in payload["note"]


def test_amount_field_is_rejected():
    with pytest.raises(ValueError):
        funnel.check_no_money({"episode_id": "EP-999", "amount": 1000})


def test_volume_metrics_match_hand_count():
    result = funnel.compute(funnel.load())
    assert result["F1"]["value"] == 3.0
    assert result["F1"]["num"] == 6 and result["F1"]["den"] == 2
    assert result["F2"]["value"] == 14770
    assert result["F3"]["value"] == 2250
    assert result["F4"]["value"] == 143
    assert result["F6"]["value"] == 67


def test_rate_metrics_match_hand_count():
    result = funnel.compute(funnel.load())
    assert result["F5"]["value"] == 0.7483
    assert result["F7"]["value"] == 0.4685
    assert result["F8"]["value"] == 0.4179
    assert result["F10"]["value"] == 0.6667
    assert result["F11"]["value"] == 1.0
    assert result["F12"]["value"] == 0.8333


def test_every_metric_has_numerator_and_definition():
    result = funnel.compute(funnel.load())
    assert len(result) == 12
    for mid, item in result.items():
        assert item["num"] is not None, mid
        assert item["name"], mid
        assert item["unit"], mid


def test_report_lines_cover_all_metrics():
    lines = funnel.report_lines()
    assert len(lines) == 12
    assert lines[0].startswith("F1 | 节目产能")
    assert "74.8%" in " ".join(lines)
