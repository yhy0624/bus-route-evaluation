from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from app.config import get_settings


class RuleConfigurationError(RuntimeError):
    pass


@lru_cache
def load_rules(path: str | None = None) -> dict[str, Any]:
    rule_path = Path(path) if path else get_settings().rule_file
    if not rule_path.exists():
        raise RuleConfigurationError(f"规则文件不存在：{rule_path}")

    with rule_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    required = {"version", "thresholds", "scoring", "grades"}
    missing = required - set(data or {})
    if missing:
        raise RuleConfigurationError(f"规则文件缺少字段：{sorted(missing)}")
    return data
