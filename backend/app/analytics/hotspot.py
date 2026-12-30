import math
from dataclasses import dataclass
from typing import Iterable

from app.analytics.base import Analyzer


@dataclass(frozen=True)
class HotspotCluster:
    cluster_id: int
    center_lat: float
    center_lon: float
    report_count: int
    top_category_id: int | None
    report_ids: tuple[int, ...]


class DBSCANHotspot(Analyzer):
    def __init__(self, eps_m: float = 100.0, min_samples: int = 5):
        self.eps_m = eps_m
        self.min_samples = min_samples

    @staticmethod
    def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        earth_radius_m = 6_371_000.0
        lat_a, lat_b = math.radians(lat1), math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        a = (
            math.sin(delta_lat / 2) ** 2
            + math.cos(lat_a) * math.cos(lat_b) * math.sin(delta_lon / 2) ** 2
        )
        return earth_radius_m * 2 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1 - a)))

    def analyze(self, reports: Iterable[object]) -> list[HotspotCluster]:
        points = list(reports)
        labels = [None] * len(points)
        cluster_number = 0

        neighbors = []
        for index, point in enumerate(points):
            found = []
            for candidate_index, candidate in enumerate(points):
                if self.haversine_m(
                    float(point.latitude),
                    float(point.longitude),
                    float(candidate.latitude),
                    float(candidate.longitude),
                ) <= self.eps_m:
                    found.append(candidate_index)
            neighbors.append(found)

        for index in range(len(points)):
            if labels[index] is not None:
                continue
            if len(neighbors[index]) < self.min_samples:
                labels[index] = -1
                continue

            cluster_number += 1
            labels[index] = cluster_number
            queue = list(neighbors[index])
            cursor = 0
            while cursor < len(queue):
                neighbor_index = queue[cursor]
                cursor += 1
                if labels[neighbor_index] == -1:
                    labels[neighbor_index] = cluster_number
                if labels[neighbor_index] is not None:
                    continue
                labels[neighbor_index] = cluster_number
                if len(neighbors[neighbor_index]) >= self.min_samples:
                    for expanded_index in neighbors[neighbor_index]:
                        if expanded_index not in queue:
                            queue.append(expanded_index)

        clusters: list[HotspotCluster] = []
        for cluster_id in range(1, cluster_number + 1):
            members = [points[index] for index, label in enumerate(labels) if label == cluster_id]
            if not members:
                continue
            center_lat = sum(float(member.latitude) for member in members) / len(members)
            center_lon = sum(float(member.longitude) for member in members) / len(members)
            category_counts: dict[int, int] = {}
            for member in members:
                category_id = int(member.category_id)
                category_counts[category_id] = category_counts.get(category_id, 0) + 1
            top_category_id = max(category_counts, key=category_counts.get) if category_counts else None
            clusters.append(HotspotCluster(
                cluster_id=cluster_id,
                center_lat=round(center_lat, 6),
                center_lon=round(center_lon, 6),
                report_count=len(members),
                top_category_id=top_category_id,
                report_ids=tuple(int(member.id) for member in members),
            ))
        return clusters
