from dataclasses import dataclass

from fastapi.testclient import TestClient
from sklearn.cluster import DBSCAN

from app.analytics.hotspot import DBSCANHotspot
from app.core.database import SessionLocal
from app.core.security import create_access_token
from app.main import app
from app.models import User


client = TestClient(app)


@dataclass
class Point:
    id: int
    latitude: float
    longitude: float
    category_id: int


def _headers(email: str) -> dict[str, str]:
    with SessionLocal() as session:
        user = session.query(User).filter(User.email == email).first()
        assert user is not None
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


def test_scratch_dbscan_finds_cluster_and_noise():
    base_lat, base_lon = 27.691, 85.222
    points = [
        Point(index + 1, base_lat + index * 0.0002, base_lon + index * 0.0002, 1)
        for index in range(5)
    ]
    points.append(Point(99, 27.720, 85.260, 3))

    clusters = DBSCANHotspot(eps_m=100.0, min_samples=5).analyze(points)

    assert len(clusters) == 1
    assert clusters[0].report_count == 5
    assert 99 not in clusters[0].report_ids


def test_scratch_dbscan_agrees_with_sklearn_haversine():
    points = [
        Point(index + 1, 27.691 + index * 0.0002, 85.222 + index * 0.0002, 1)
        for index in range(5)
    ]
    points.append(Point(99, 27.720, 85.260, 3))
    scratch = DBSCANHotspot(eps_m=100.0, min_samples=5).analyze(points)

    import math
    coordinates = [(math.radians(point.latitude), math.radians(point.longitude)) for point in points]
    labels = DBSCAN(
        eps=100 / 6_371_000,
        min_samples=5,
        metric="haversine",
        algorithm="ball_tree",
    ).fit_predict(coordinates)

    sklearn_cluster_count = len(set(labels) - {-1})
    assert len(scratch) == sklearn_cluster_count


def test_dashboard_and_hotspots_role_and_pagination():
    officer_headers = _headers("officer@example.com")

    dashboard = client.get("/api/v1/analytics/summary", headers=officer_headers)
    assert dashboard.status_code == 200
    body = dashboard.json()
    assert body["summary"]["total_reports"] >= 0
    assert isinstance(body["monthly_trend"], list)
    assert isinstance(body["three_month_forecast"], int)

    hotspots = client.get(
        "/api/v1/analytics/hotspots?page=1&page_size=20",
        headers=officer_headers,
    )
    assert hotspots.status_code == 200
    assert hotspots.json()["page"] == 1
    assert hotspots.json()["page_size"] == 20

    citizen_headers = _headers("citizen1@example.com")
    forbidden = client.get("/api/v1/analytics/summary", headers=citizen_headers)
    assert forbidden.status_code == 403
