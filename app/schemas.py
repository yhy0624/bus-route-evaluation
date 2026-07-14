from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


CoordinateSystem = Literal["WGS84", "GCJ02", "CGCS2000", "UNKNOWN"]
MetricStatus = Literal["good", "warning", "poor", "unknown"]


class Coordinate(BaseModel):
    longitude: float = Field(ge=-180, le=180)
    latitude: float = Field(ge=-90, le=90)


class Stop(Coordinate):
    stop_id: str | None = None
    name: str = Field(min_length=1)
    sequence: int | None = Field(default=None, ge=1)


class RouteInput(BaseModel):
    city: str = Field(min_length=1)
    route_name: str = Field(min_length=1)
    direction: str = "未说明"
    coordinate_system: CoordinateSystem = "WGS84"
    source: str = "user_input"
    source_time: str | None = None
    stops: list[Stop] = Field(min_length=2)
    shape: list[Coordinate] | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_stop_sequence(self) -> "RouteInput":
        sequences = [s.sequence for s in self.stops if s.sequence is not None]
        if sequences and sequences != sorted(sequences):
            raise ValueError("站点 sequence 必须按升序排列")
        return self


class MetricResult(BaseModel):
    indicator_id: str
    name: str
    value: float | int | None
    unit: str
    status: MetricStatus
    explanation: str
    evidence: dict[str, Any] = Field(default_factory=dict)


class Issue(BaseModel):
    issue_type: str
    severity: Literal["low", "medium", "high"]
    location: str
    description: str
    evidence: dict[str, Any] = Field(default_factory=dict)
    recommendation: str


class RouteSummary(BaseModel):
    city: str
    route_name: str
    direction: str
    coordinate_system: CoordinateSystem
    stop_count: int
    source: str


class EvaluationResult(BaseModel):
    route: RouteSummary
    rule_version: str
    score: float = Field(ge=0, le=100)
    grade: str
    metrics: list[MetricResult]
    issues: list[Issue]
    limitations: list[str]
    report_markdown: str


class AmapRouteCandidate(BaseModel):
    route_id: str
    name: str
    route_type: str | None = None
    start_stop: str | None = None
    end_stop: str | None = None
    start_time: str | None = None
    end_time: str | None = None
    company: str | None = None
    distance_km: float | None = None
    reverse_route_id: str | None = None
    coordinate_system: Literal["GCJ02"] = "GCJ02"
    stops: list[Stop]
    shape: list[Coordinate]
    raw: dict[str, Any] = Field(default_factory=dict)

    def to_route_input(self, city: str) -> RouteInput:
        return RouteInput(
            city=city,
            route_name=self.name,
            direction=f"{self.start_stop or '未知'} → {self.end_stop or '未知'}",
            coordinate_system="GCJ02",
            source="amap_bus_api",
            stops=self.stops,
            shape=self.shape or None,
            metadata={
                "amap_route_id": self.route_id,
                "company": self.company,
                "start_time": self.start_time,
                "end_time": self.end_time,
                "declared_distance_km": self.distance_km,
                "reverse_route_id": self.reverse_route_id,
            },
        )
