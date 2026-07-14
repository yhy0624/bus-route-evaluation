import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.metrics import evaluate_route
from app.schemas import RouteInput

payload = json.loads(
    (ROOT / "data" / "sample_route.json").read_text(encoding="utf-8")
)
route = RouteInput.model_validate(payload)
result = evaluate_route(route)
print(result.report_markdown)
