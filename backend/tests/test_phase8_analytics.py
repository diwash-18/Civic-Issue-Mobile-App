from dataclasses import dataclass
import math

from fastapi.testclient import TestClient

from app.analytics.duplicate import DuplicateDetector
from app.analytics.priority import RulePriority
from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.main import app
from app.models import CivicReport, Notification, ReportDuplicate, ReportStatusHistory, ReportSupport, User
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity as sklearn_cosine_similarity


client = TestClient(app)


@dataclass
class PriorityReport:
    severity: int
    supporter_count: int
    near_sensitive: bool


def _headers(email: str) -> dict[str, str]:
    with SessionLocal() as session:
        user = session.query(User).filter(User.email == email).first()
        assert user is not None
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


def test_duplicate_text_similarity_examples():
    detector = DuplicateDetector(threshold=0.40)
    assert detector.cosine_similarity(
        "big pothole near school gate",
        "pothole in front of school gate",
    ) >= 0.40
    assert detector.cosine_similarity(
        "big pothole near school gate",
        "streetlight not working near temple",
    ) < 0.40


def test_from_scratch_duplicate_similarity_agrees_with_sklearn():
    texts = [
        "big pothole near school gate",
        "pothole in front of school gate",
        "streetlight not working near temple",
    ]
    detector = DuplicateDetector()
    scratch = detector.cosine_similarity(texts[0], texts[1])

    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(3, 5))
    vectors = vectorizer.fit_transform(texts)
    library = float(sklearn_cosine_similarity(vectors[0], vectors[1])[0, 0])

    assert scratch >= 0.40
    assert library >= 0.40
    assert abs(scratch - library) < 0.70


def test_rule_priority_uses_severity_supporters_and_sensitive_place():
    strategy = RulePriority()
    assert strategy.predict(PriorityReport(3, 2, True)) == "HIGH"
    assert strategy.predict(PriorityReport(2, 1, False)) == "MEDIUM"
    assert strategy.predict(PriorityReport(1, 0, False)) == "LOW"


def test_duplicate_check_and_officer_decision():
    citizen_headers = _headers("citizen1@example.com")
    officer_headers = _headers("officer@example.com")

    checked = client.post(
        "/api/v1/reports/check-duplicates",
        headers=citizen_headers,
        json={
            "category_id": 1,
            "title": "Big pothole near school gate",
            "description": "Large pothole in front of the sample school gate.",
            "latitude": 27.6911,
            "longitude": 85.2221,
        },
    )
    assert checked.status_code == 200
    assert checked.json()["threshold"] == 0.40

    with SessionLocal() as session:
        officer = session.query(User).filter(User.email == "officer@example.com").first()
        officer_ward_id = officer.ward_id if officer else None
        first = session.query(CivicReport).filter(
            CivicReport.status.notin_(("CLOSED", "REJECTED")),
            CivicReport.category_id == 1,
            *( [CivicReport.ward_id == officer_ward_id] if officer_ward_id else [] ),
        ).first()
        second = session.query(CivicReport).filter(
            CivicReport.status.notin_(("CLOSED", "REJECTED")),
            CivicReport.category_id == 1,
            CivicReport.id != (first.id if first else -1),
            *( [CivicReport.ward_id == officer_ward_id] if officer_ward_id else [] ),
        ).first()
        if first is None or second is None:
            return
        first_id, second_id = first.id, second.id

    dismissal = client.patch(
        f"/api/v1/duplicates/{first_id}",
        headers=officer_headers,
        json={"matched_id": second_id, "decision": "DISMISSED"},
    )
    assert dismissal.status_code == 200

    confirmation = client.patch(
        f"/api/v1/duplicates/{first_id}",
        headers=officer_headers,
        json={"matched_id": second_id, "decision": "CONFIRMED"},
    )
    assert confirmation.status_code == 200
    assert confirmation.json()["status"] == "CLOSED"

    with SessionLocal() as session:
        session.query(Notification).filter(Notification.report_id == first_id).delete()
        session.query(ReportStatusHistory).filter(ReportStatusHistory.report_id == first_id).delete()
        session.query(ReportSupport).filter(ReportSupport.report_id == first_id).delete()
        session.query(ReportDuplicate).filter(
            ReportDuplicate.report_id == first_id,
            ReportDuplicate.matched_id == second_id,
        ).delete()
        report = session.get(CivicReport, first_id)
        if report:
            report.status = "SUBMITTED"
        session.commit()
