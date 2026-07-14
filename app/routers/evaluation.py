from fastapi import APIRouter

from app.metrics import evaluate_route
from app.schemas import EvaluationResult, RouteInput

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


@router.post("", response_model=EvaluationResult)
def create_evaluation(route: RouteInput) -> EvaluationResult:
    return evaluate_route(route)
