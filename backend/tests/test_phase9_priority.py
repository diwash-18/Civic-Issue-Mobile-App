from dataclasses import dataclass
from pathlib import Path

from app.analytics.priority import ForestPriority, RulePriority
from app.analytics.train_priority import train


@dataclass
class PriorityReport:
    severity: int
    supporter_count: int
    near_sensitive: bool
    category_id: int = 1
    ward_id: int = 1
    reopen_count: int = 0
    keyword_flags: dict[str, bool] | None = None
    hour: int = 12
    month: int = 1


def test_training_script_produces_stratified_evaluation():
    result = train()
    assert result["row_count"] == 300
    assert result["train_count"] == 240
    assert result["test_count"] == 60
    assert 0.0 <= result["accuracy"] <= 1.0
    assert len(result["confusion_matrix"]) == 3
    model_path = Path(__file__).resolve().parents[1] / "app" / "analytics" / "priority_model.joblib"
    assert model_path.exists()


def test_forest_priority_uses_model_or_rule_fallback():
    fallback = RulePriority()
    forest = ForestPriority(fallback, model_path=Path("does-not-exist.joblib"))
    report = PriorityReport(
        severity=1,
        supporter_count=0,
        near_sensitive=False,
        keyword_flags={"danger": False, "accident": False, "flood": False},
    )
    predicted = forest.predict(report)
    assert predicted in {"LOW", "MEDIUM", "HIGH"}
    assert forest.predict(PriorityReport(3, 2, True, keyword_flags={})) == "HIGH"
