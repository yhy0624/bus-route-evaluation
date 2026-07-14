from fastapi import FastAPI

from app.config import get_settings
from app.routers import evaluation, routes

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="公交线路工程评价 MVP：确定性指标计算、规则评分和报告输出。",
)

app.include_router(evaluation.router, prefix="/api/v1")
app.include_router(routes.router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name, "version": "0.1.0"}
