from __future__ import annotations

from typing import Any

import httpx

from app.schemas import AmapRouteCandidate, Coordinate, Stop


class AmapConfigurationError(RuntimeError):
    pass


class AmapApiError(RuntimeError):
    pass


def _parse_location(value: str) -> Coordinate:
    longitude, latitude = value.split(",", maxsplit=1)
    return Coordinate(longitude=float(longitude), latitude=float(latitude))


def _parse_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


async def search_bus_lines(
    city: str,
    keywords: str,
    api_key: str,
    timeout_seconds: float = 20.0,
) -> list[AmapRouteCandidate]:
    if not api_key:
        raise AmapConfigurationError("未配置 AMAP_WEB_SERVICE_KEY")

    params = {
        "key": api_key,
        "city": city,
        "keywords": keywords,
        "extensions": "all",
        "output": "JSON",
        "offset": 20,
        "page": 1,
    }

    async with httpx.AsyncClient(timeout=timeout_seconds) as client:
        response = await client.get(
            "https://restapi.amap.com/v3/bus/linename",
            params=params,
        )
        response.raise_for_status()
        payload = response.json()

    if str(payload.get("status")) != "1":
        raise AmapApiError(
            f"高德公交查询失败：{payload.get('info', '未知错误')} "
            f"({payload.get('infocode', '无错误码')})"
        )

    candidates: list[AmapRouteCandidate] = []
    for line in payload.get("buslines") or []:
        shape: list[Coordinate] = []
        for item in (line.get("polyline") or "").split(";"):
            if not item or "," not in item:
                continue
            try:
                shape.append(_parse_location(item))
            except (TypeError, ValueError):
                continue

        stops: list[Stop] = []
        for index, stop in enumerate(line.get("busstops") or [], start=1):
            location = stop.get("location")
            if not location or "," not in location:
                continue
            try:
                coordinate = _parse_location(location)
            except (TypeError, ValueError):
                continue

            try:
                sequence = int(stop.get("sequence") or index)
            except (TypeError, ValueError):
                sequence = index

            stops.append(
                Stop(
                    stop_id=str(stop.get("id") or "") or None,
                    name=str(stop.get("name") or f"未命名站点{index}"),
                    sequence=sequence,
                    longitude=coordinate.longitude,
                    latitude=coordinate.latitude,
                )
            )

        if len(stops) < 2:
            continue

        candidates.append(
            AmapRouteCandidate(
                route_id=str(line.get("id") or ""),
                name=str(line.get("name") or keywords),
                route_type=line.get("type"),
                start_stop=line.get("start_stop"),
                end_stop=line.get("end_stop"),
                start_time=line.get("start_time"),
                end_time=line.get("end_time"),
                company=line.get("company"),
                distance_km=_parse_float(line.get("distance")),
                reverse_route_id=line.get("direc"),
                stops=stops,
                shape=shape,
                raw={
                    "status": line.get("status"),
                    "loop": line.get("loop"),
                    "basic_price": line.get("basic_price"),
                    "total_price": line.get("total_price"),
                },
            )
        )
    return candidates
