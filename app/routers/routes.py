from fastapi import APIRouter, Depends, HTTPException, Query

from app.config import Settings, get_settings
from app.providers.amap import (
    AmapApiError,
    AmapConfigurationError,
    search_bus_lines,
)
from app.schemas import AmapRouteCandidate

router = APIRouter(prefix="/routes", tags=["routes"])


@router.get("/amap/search", response_model=list[AmapRouteCandidate])
async def search_amap_routes(
    city: str = Query(min_length=1),
    keywords: str = Query(min_length=1),
    settings: Settings = Depends(get_settings),
) -> list[AmapRouteCandidate]:
    try:
        return await search_bus_lines(
            city=city,
            keywords=keywords,
            api_key=settings.amap_web_service_key,
            timeout_seconds=settings.http_timeout_seconds,
        )
    except AmapConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AmapApiError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
