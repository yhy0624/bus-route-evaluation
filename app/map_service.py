from __future__ import annotations

import folium

from app.schemas import EvaluationResult, RouteInput


def build_route_map(route: RouteInput, result: EvaluationResult) -> folium.Map:
    center = [
        sum(stop.latitude for stop in route.stops) / len(route.stops),
        sum(stop.longitude for stop in route.stops) / len(route.stops),
    ]
    route_map = folium.Map(location=center, zoom_start=13, control_scale=True)

    points = route.shape or route.stops
    folium.PolyLine(
        locations=[(point.latitude, point.longitude) for point in points],
        tooltip=f"{route.route_name} {route.direction}",
        weight=5,
    ).add_to(route_map)

    issue_locations = {issue.location for issue in result.issues}

    for index, stop in enumerate(route.stops, start=1):
        folium.Marker(
            location=(stop.latitude, stop.longitude),
            tooltip=f"{index}. {stop.name}",
            popup=(
                f"<b>{index}. {stop.name}</b><br>"
                f"经度：{stop.longitude}<br>"
                f"纬度：{stop.latitude}<br>"
                f"坐标系：{route.coordinate_system}"
            ),
        ).add_to(route_map)

    for a, b in zip(route.stops, route.stops[1:]):
        location_name = f"{a.name}—{b.name}"
        if location_name in issue_locations:
            folium.PolyLine(
                locations=[(a.latitude, a.longitude), (b.latitude, b.longitude)],
                tooltip=f"异常区段：{location_name}",
                weight=8,
                opacity=0.8,
            ).add_to(route_map)

    return route_map
