from collections import Counter
from datetime import datetime
from pathlib import Path
import json

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split


BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent
MOCK_DIR = PROJECT_ROOT / "database" / "mock_data"
MODEL_PATH = Path(__file__).resolve().parent / "priority_model.joblib"


def load_json(name: str) -> list[dict]:
    with (MOCK_DIR / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def train() -> dict:
    reports = load_json("reports.json")
    categories = load_json("categories.json")
    support_rows = load_json("supports.json")
    history_rows = load_json("history.json")

    category_severity = {row["name"]: row["severity"] for row in categories}
    category_ids = {row["name"]: index + 1 for index, row in enumerate(categories)}
    supporter_counts = Counter(row["ref_code"] for row in support_rows)
    reopen_counts = Counter(
        row["ref_code"]
        for row in history_rows
        if row["new_status"] == "REOPENED"
    )

    features: list[list[int | bool]] = []
    targets: list[str] = []
    for report in reports:
        created = parse_timestamp(report["created_at"])
        text = f"{report['title']} {report['description']}".lower()
        ref_code = report["ref_code"]
        features.append([
            category_severity.get(report["category"], 1),
            supporter_counts.get(ref_code, 0),
            bool(report["near_sensitive"]),
            category_ids.get(report["category"], 0),
            int(report["ward_no"]),
            reopen_counts.get(ref_code, 0),
            "danger" in text,
            "accident" in text,
            "flood" in text,
            created.hour,
            created.month,
        ])
        targets.append(report["priority"])

    train_features, test_features, train_targets, test_targets = train_test_split(
        features,
        targets,
        test_size=0.20,
        random_state=42,
        stratify=targets,
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(train_features, train_targets)
    predictions = model.predict(test_features)

    labels = ["LOW", "MEDIUM", "HIGH"]
    report = classification_report(
        test_targets,
        predictions,
        labels=labels,
        zero_division=0,
        output_dict=True,
    )
    matrix = confusion_matrix(test_targets, predictions, labels=labels)

    bundle = {
        "model": model,
        "feature_names": [
            "category_severity",
            "supporters",
            "near_sensitive",
            "category_id",
            "ward_id",
            "reopen_count",
            "keyword_danger",
            "keyword_accident",
            "keyword_flood",
            "hour",
            "month",
        ],
        "labels": labels,
        "trained_on": "database/mock_data/*.json (synthetic academic sample data)",
        "random_state": 42,
    }
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, MODEL_PATH)

    return {
        "row_count": len(reports),
        "train_count": len(train_targets),
        "test_count": len(test_targets),
        "accuracy": accuracy_score(test_targets, predictions),
        "weighted_f1": f1_score(test_targets, predictions, average="weighted", zero_division=0),
        "classification": report,
        "confusion_matrix": matrix.tolist(),
        "labels": labels,
        "model_path": str(MODEL_PATH.relative_to(PROJECT_ROOT)).replace("\\", "/"),
    }


def main() -> int:
    result = train()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
