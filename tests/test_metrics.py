import json
from pathlib import Path

from app.metrics import evaluate_route
from app.schemas import RouteInput

ROOT = Path(__file__).resolve().parents[1]


def load_sample() -> RouteInput:
    payload = json.loads(
        (ROOT / "data" / "sample_route.json").read_text(encoding="utf-8")
    )
    return RouteInput.model_validate(payload)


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
