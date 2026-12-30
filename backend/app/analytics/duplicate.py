import math
import re
from dataclasses import dataclass
from typing import Iterable

from app.analytics.base import Analyzer


@dataclass(frozen=True)
class DuplicateCandidate:
    report_id: int
    ref_code: str
    title: str
    status: str
    category_id: int
    ward_id: int
    latitude: float
    longitude: float
    similarity: float
    distance_m: float


class TextVectorizer:
    @staticmethod
    def clean(text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
        return " ".join(text.split())

    @staticmethod
    def character_ngrams(text: str, minimum: int = 3, maximum: int = 5) -> list[str]:
        cleaned = f" {TextVectorizer.clean(text)} "
        grams: list[str] = []
        for size in range(minimum, maximum + 1):
            grams.extend(cleaned[index:index + size] for index in range(len(cleaned) - size + 1))
        return grams


class DuplicateDetector(Analyzer):
    def __init__(self, threshold: float = 0.40, radius_m: float = 200.0):
        self.threshold = threshold
        self.radius_m = radius_m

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

    def cosine_similarity(self, left: str, right: str) -> float:
        left_terms = TextVectorizer.character_ngrams(left)
        right_terms = TextVectorizer.character_ngrams(right)
        left_counts: dict[str, int] = {}
        right_counts: dict[str, int] = {}
        for term in left_terms:
            left_counts[term] = left_counts.get(term, 0) + 1
        for term in right_terms:
            right_counts[term] = right_counts.get(term, 0) + 1
        dot = sum(count * right_counts.get(term, 0) for term, count in left_counts.items())
        left_norm = math.sqrt(sum(count * count for count in left_counts.values()))
        right_norm = math.sqrt(sum(count * count for count in right_counts.values()))
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return dot / (left_norm * right_norm)

    def analyze(
        self,
        report_text: str,
        latitude: float,
        longitude: float,
        candidates: Iterable[tuple[object, str]],
    ) -> list[DuplicateCandidate]:
        matches: list[DuplicateCandidate] = []
        for report, candidate_text in candidates:
            distance_m = self.haversine_m(
                latitude,
                longitude,
                float(report.latitude),
                float(report.longitude),
            )
            if distance_m > self.radius_m:
                continue
            similarity = self.cosine_similarity(report_text, candidate_text)
            if similarity >= self.threshold:
                matches.append(DuplicateCandidate(
                    report_id=report.id,
                    ref_code=report.ref_code,
                    title=report.title,
                    status=report.status,
                    category_id=report.category_id,
                    ward_id=report.ward_id,
                    latitude=float(report.latitude),
                    longitude=float(report.longitude),
                    similarity=round(similarity, 4),
                    distance_m=round(distance_m, 2),
                ))
        matches.sort(key=lambda item: (-item.similarity, item.distance_m))
        return matches[:3]
