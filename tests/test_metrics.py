import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.metrics import evaluate_route
from app.schemas import RouteInput

ROOT = Path(__file__).resolve().parents[1]


def load_sample() -> RouteInput:
    payload = json.loads(
        (ROOT / "data" / "sample_route.json").read_text(encoding="utf-8")
    )
    return RouteInput.model_validate(payload)


def load_sample_payload() -> dict:
    return json.loads(
        (ROOT / "data" / "sample_route.json").read_text(encoding="utf-8")
    )


def test_sample_route_evaluates():
    result = evaluate_route(load_sample())
    assert result.route.stop_count == 8
    assert 0 <= result.score <= 100
    assert result.rule_version == "0.1.0-mvp"
    assert any(
        metric.indicator_id == "average_stop_spacing"
        for metric in result.metrics
    )
    assert result.report_markdown.startswith("# 北京市示例公交1路")


def test_sample_has_detectable_issue():
    result = evaluate_route(load_sample())
    assert len(result.issues) >= 1


def test_route_rejects_duplicate_sequence():
    payload = load_sample_payload()
    payload["stops"][1]["sequence"] = payload["stops"][0]["sequence"]

    with pytest.raises(ValidationError) as exc_info:
        RouteInput.model_validate(payload)

    message = str(exc_info.value)
    assert "重复 sequence" in message
    assert "示例总站" in message
    assert "西城路口" in message


def test_route_rejects_duplicate_non_empty_stop_id():
    payload = load_sample_payload()
    payload["stops"][1]["stop_id"] = payload["stops"][0]["stop_id"]

    with pytest.raises(ValidationError) as exc_info:
        RouteInput.model_validate(payload)

    message = str(exc_info.value)
    assert "重复 stop_id" in message
    assert "示例总站" in message
    assert "西城路口" in message


def test_route_allows_duplicate_empty_stop_id():
    payload = load_sample_payload()
    payload["stops"][0]["stop_id"] = ""
    payload["stops"][1]["stop_id"] = ""

    RouteInput.model_validate(payload)


def test_route_rejects_consecutive_duplicate_coordinates():
    payload = load_sample_payload()
    payload["stops"][1]["longitude"] = payload["stops"][0]["longitude"]
    payload["stops"][1]["latitude"] = payload["stops"][0]["latitude"]

    with pytest.raises(ValidationError) as exc_info:
        RouteInput.model_validate(payload)

    message = str(exc_info.value)
    assert "连续站点坐标重复" in message
    assert "示例总站" in message
    assert "西城路口" in message
