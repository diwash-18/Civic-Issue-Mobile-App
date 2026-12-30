from abc import ABC, abstractmethod
from typing import Protocol


class PriorityReport(Protocol):
    severity: int
    supporter_count: int
    near_sensitive: bool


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
    def __init__(self, fallback: PriorityStrategy):
        self._fallback = fallback

    def predict(self, report: PriorityReport) -> str:
        return self._fallback.predict(report)
