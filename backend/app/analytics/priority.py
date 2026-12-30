from abc import ABC, abstractmethod
from typing import Protocol
from pathlib import Path

import joblib


class PriorityReport(Protocol):
    severity: int
    supporter_count: int
    near_sensitive: bool
    category_id: int
    ward_id: int
    reopen_count: int
    keyword_flags: dict[str, bool]
    hour: int
    month: int


class PriorityStrategy(ABC):
    @abstractmethod
    def predict(self, report: PriorityReport) -> str:
        raise NotImplementedError


class RulePriority(PriorityStrategy):
    def predict(self, report: PriorityReport) -> str:
        score = report.severity + min(report.supporter_count, 3)
        if report.near_sensitive:
            score += 3
        if score >= 6:
            return "HIGH"
        if score >= 3:
            return "MEDIUM"
        return "LOW"


class ForestPriority(PriorityStrategy):
    def __init__(
        self,
        fallback: PriorityStrategy,
        model_path: str | Path | None = None,
    ):
        self._fallback = fallback
        self._model_path = (
            Path(model_path)
            if model_path is not None
            else Path(__file__).resolve().with_name("priority_model.joblib")
        )
        self._bundle = None
        if self._model_path.exists():
            try:
                self._bundle = joblib.load(self._model_path)
            except (OSError, ValueError, TypeError):
                self._bundle = None

    def predict(self, report: PriorityReport) -> str:
        if self._bundle is not None:
            model = self._bundle["model"]
            values = [
                getattr(report, "severity", 1),
                getattr(report, "supporter_count", 0),
                getattr(report, "near_sensitive", False),
                getattr(report, "category_id", 0),
                getattr(report, "ward_id", 0),
                getattr(report, "reopen_count", 0),
                getattr(report, "keyword_flags", {}).get("danger", False),
                getattr(report, "keyword_flags", {}).get("accident", False),
                getattr(report, "keyword_flags", {}).get("flood", False),
                getattr(report, "hour", 12),
                getattr(report, "month", 1),
            ]
            predicted = model.predict([values])[0]
            if predicted in {"LOW", "MEDIUM", "HIGH"}:
                return str(predicted)
        return self._fallback.predict(report)
