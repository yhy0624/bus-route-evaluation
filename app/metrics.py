from __future__ import annotations

from dataclasses import dataclass
from statistics import mean

from pyproj import Geod

from app.report import build_markdown_report
from app.rules import load_rules
from app.schemas import (
    Coordinate,
    EvaluationResult,
    Issue,
    MetricResult,
    RouteInput,
    RouteSummary,
)

GEOD = Geod(ellps="WGS84")


@dataclass(frozen=True)
class SegmentDistance:
    index: int
    from_name: str
    to_name: str
    distance_m: float


def geodesic_distance_m(a: Coordinate, b: Coordinate) -> float:
    _, _, distance = GEOD.inv(a.longitude, a.latitude, b.longitude, b.latitude)
    return float(abs(distance))


def polyline_length_m(points: list[Coordinate]) -> float:
    return sum(geodesic_distance_m(a, b) for a, b in zip(points, points[1:]))


def _metric(
    indicator_id: str,
    name: str,
    value: float | int | None,
    unit: str,
    status: str,
    explanation: str,
    **evidence,
) -> MetricResult:
    return MetricResult(
        indicator_id=indicator_id,
        name=name,
        value=value,
        unit=unit,
        status=status,
        explanation=explanation,
        evidence=evidence,
    )


def evaluate_route(route: RouteInput, rule_path: str | None = None) -> EvaluationResult:
    rules = load_rules(rule_path)
    thresholds = rules["thresholds"]
    scoring = rules["scoring"]

    stop_segments = [
        SegmentDistance(
            index=index,
            from_name=a.name,
            to_name=b.name,
            distance_m=geodesic_distance_m(a, b),
        )
        for index, (a, b) in enumerate(zip(route.stops, route.stops[1:]), start=1)
    ]

    route_points: list[Coordinate] = route.shape or [
        Coordinate(longitude=stop.longitude, latitude=stop.latitude)
        for stop in route.stops
    ]

    route_length_m = polyline_length_m(route_points)
    direct_distance_m = geodesic_distance_m(route.stops[0], route.stops[-1])
    spacing_values = [segment.distance_m for segment in stop_segments]

    avg_spacing = mean(spacing_values)
    min_spacing = min(spacing_values)
    max_spacing = max(spacing_values)

    min_allowed = float(thresholds["stop_spacing_min_m"])
    max_allowed = float(thresholds["stop_spacing_max_m"])
    short_segments = [s for s in stop_segments if s.distance_m < min_allowed]
    long_segments = [s for s in stop_segments if s.distance_m > max_allowed]

    if direct_distance_m >= float(thresholds.get("minimum_direct_distance_m", 100)):
        nonlinear = route_length_m / direct_distance_m
    else:
        nonlinear = None

    metrics: list[MetricResult] = [
        _metric(
            "stop_count", "站点数量", len(route.stops), "个",
            "good" if len(route.stops) >= 3 else "poor",
            "按输入站点列表统计。", source=route.source,
        ),
        _metric(
            "estimated_route_length", "线路长度",
            round(route_length_m / 1000, 3), "km", "good",
            "优先按 shape 折线计算；无 shape 时按相邻站点直线连接估算。",
            calculation_basis="shape" if route.shape else "stop_chords",
            point_count=len(route_points),
        ),
        _metric(
            "average_stop_spacing", "平均站距", round(avg_spacing, 1), "m",
            "warning" if short_segments or long_segments else "good",
            "按相邻站点的大地线距离计算。",
            minimum_threshold_m=min_allowed, maximum_threshold_m=max_allowed,
        ),
        _metric(
            "minimum_stop_spacing", "最小站距", round(min_spacing, 1), "m",
            "poor" if min_spacing < min_allowed else "good",
            "用于识别过密站点。", threshold_m=min_allowed,
        ),
        _metric(
            "maximum_stop_spacing", "最大站距", round(max_spacing, 1), "m",
            "poor" if max_spacing > max_allowed else "good",
            "用于识别服务空缺或站距过大的区段。", threshold_m=max_allowed,
        ),
        _metric(
            "direct_distance", "起终点直线距离",
            round(direct_distance_m / 1000, 3), "km", "good",
            "按起点与终点的大地线距离计算。",
        ),
    ]

    if nonlinear is None:
        nonlinear_status = "unknown"
        nonlinear_explanation = "起终点距离过短或属于环线，不能可靠计算非直线系数。"
    elif nonlinear >= float(thresholds["nonlinear_coefficient_poor"]):
        nonlinear_status = "poor"
        nonlinear_explanation = "线路走向相对起终点直线距离明显迂回。"
    elif nonlinear >= float(thresholds["nonlinear_coefficient_warn"]):
        nonlinear_status = "warning"
        nonlinear_explanation = "线路存在一定绕行，需要结合服务功能判断。"
    else:
        nonlinear_status = "good"
        nonlinear_explanation = "线路走向相对直接。"

    metrics.append(
        _metric(
            "nonlinear_coefficient", "非直线系数",
            round(nonlinear, 3) if nonlinear is not None else None,
            "无量纲", nonlinear_status, nonlinear_explanation,
            warn_threshold=thresholds["nonlinear_coefficient_warn"],
            poor_threshold=thresholds["nonlinear_coefficient_poor"],
        )
    )

    issues: list[Issue] = []

    for segment in short_segments:
        issues.append(
            Issue(
                issue_type="short_stop_spacing",
                severity="medium",
                location=f"{segment.from_name}—{segment.to_name}",
                description=f"相邻站距约 {segment.distance_m:.0f} 米，低于当前规则阈值 {min_allowed:.0f} 米。",
                evidence={
                    "segment_index": segment.index,
                    "distance_m": round(segment.distance_m, 1),
                    "threshold_m": min_allowed,
                },
                recommendation="结合站点客流、道路过街条件和重复服务范围，核查是否存在站点过密；不得仅凭距离直接撤站。",
            )
        )

    for segment in long_segments:
        issues.append(
            Issue(
                issue_type="long_stop_spacing",
                severity="high",
                location=f"{segment.from_name}—{segment.to_name}",
                description=f"相邻站距约 {segment.distance_m:.0f} 米，高于当前规则阈值 {max_allowed:.0f} 米。",
                evidence={
                    "segment_index": segment.index,
                    "distance_m": round(segment.distance_m, 1),
                    "threshold_m": max_allowed,
                },
                recommendation="核查区段沿线人口、用地、道路停靠条件和步行可达性，评估增设站点或调整站位的必要性。",
            )
        )

    if nonlinear is not None and nonlinear >= float(thresholds["nonlinear_coefficient_warn"]):
        issues.append(
            Issue(
                issue_type="route_circuity",
                severity="high" if nonlinear_status == "poor" else "medium",
                location="全线",
                description=f"非直线系数为 {nonlinear:.2f}，达到当前规则的关注阈值。",
                evidence={
                    "nonlinear_coefficient": round(nonlinear, 3),
                    "warn_threshold": thresholds["nonlinear_coefficient_warn"],
                },
                recommendation="结合客流目的地、片区唯一服务、道路通行条件和替代线路，检查绕行区段；不能只以系数高低判断是否截弯取直。",
            )
        )

    score = 100.0
    score -= min(
        len(short_segments) * float(scoring["short_spacing_deduction"]),
        float(scoring["short_spacing_max_deduction"]),
    )
    score -= min(
        len(long_segments) * float(scoring["long_spacing_deduction"]),
        float(scoring["long_spacing_max_deduction"]),
    )

    if nonlinear is not None:
        if nonlinear >= float(thresholds["nonlinear_coefficient_poor"]):
            score -= float(scoring["nonlinear_poor_deduction"])
        elif nonlinear >= float(thresholds["nonlinear_coefficient_warn"]):
            score -= float(scoring["nonlinear_warn_deduction"])

    score = round(max(0.0, min(100.0, score)), 1)

    grade = next(
        item["grade"]
        for item in sorted(
            rules["grades"], key=lambda x: x["minimum_score"], reverse=True
        )
        if score >= float(item["minimum_score"])
    )

    limitations = [
        "当前结果未使用客流、班次、准点率和道路拥堵数据，不能评价运力匹配与运营可靠性。",
        "当前结果未使用人口、岗位、用地和 POI 数据，不能评价真实服务覆盖和潜在需求。",
    ]

    if not route.shape:
        limitations.append(
            "未提供真实线路 shape，线路长度仅按相邻站点直线连接估算，通常会低估实际道路里程。"
        )
    if route.coordinate_system == "GCJ02":
        limitations.append(
            "输入坐标为 GCJ-02；与 WGS84、CGCS2000 或其他空间图层叠加前必须进行合规的坐标处理。"
        )

    result = EvaluationResult(
        route=RouteSummary(
            city=route.city,
            route_name=route.route_name,
            direction=route.direction,
            coordinate_system=route.coordinate_system,
            stop_count=len(route.stops),
            source=route.source,
        ),
        rule_version=str(rules["version"]),
        score=score,
        grade=grade,
        metrics=metrics,
        issues=issues,
        limitations=limitations,
        report_markdown="",
    )
    result.report_markdown = build_markdown_report(result)
    return result
