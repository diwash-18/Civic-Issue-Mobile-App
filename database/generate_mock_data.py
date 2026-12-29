import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "mock_data"
OUT.mkdir(parents=True, exist_ok=True)
random.seed(20261229)

MUNICIPALITY = "Chandragiri Municipality"
AREA_NAMES = [
    ("Thankot", 27.6910, 85.2220),
    ("Satungal", 27.6845, 85.2385),
    ("Naikap", 27.6990, 85.2510),
    ("Balambu", 27.7035, 85.2115),
    ("Matatirtha", 27.6725, 85.2575),
    ("Tinthana", 27.6795, 85.2690),
    ("Chhatreban", 27.6905, 85.2780),
    ("Kabhresthali", 27.7065, 85.2455),
    ("Baad Bhanjyang", 27.6635, 85.2300),
    ("Dahachok", 27.6580, 85.2485),
    ("Machhegaun", 27.6525, 85.2200),
    ("Manamaiju", 27.7200, 85.2650),
    ("Purano Naikap", 27.7000, 85.2630),
    ("Kholsatty", 27.6830, 85.2800),
    ("Chandragiri", 27.7110, 85.2235),
]

departments = [
    {"name": "Roads", "contact": "roads@example.com", "is_active": True},
    {"name": "Sanitation", "contact": "sanitation@example.com", "is_active": True},
    {"name": "Drainage", "contact": "drainage@example.com", "is_active": True},
    {"name": "Electricity", "contact": "electricity@example.com", "is_active": True},
    {"name": "Water", "contact": "water@example.com", "is_active": True},
    {"name": "Public Works", "contact": "publicworks@example.com", "is_active": True},
]

categories = [
    {"name": "Pothole / damaged road", "severity": 2, "department": "Roads", "sla_hours": 72, "is_active": True},
    {"name": "Garbage not collected", "severity": 2, "department": "Sanitation", "sla_hours": 48, "is_active": True},
    {"name": "Blocked or open drain / manhole", "severity": 3, "department": "Drainage", "sla_hours": 24, "is_active": True},
    {"name": "Broken streetlight", "severity": 1, "department": "Electricity", "sla_hours": 96, "is_active": True},
    {"name": "Water leakage", "severity": 2, "department": "Water", "sla_hours": 36, "is_active": True},
    {"name": "Fallen tree / obstruction", "severity": 3, "department": "Public Works", "sla_hours": 24, "is_active": True},
    {"name": "Other", "severity": 1, "department": "Public Works", "sla_hours": 120, "is_active": True},
]

wards = [
    {"municipality": MUNICIPALITY, "ward_no": i, "name": area, "latitude": lat, "longitude": lon, "sample": True}
    for i, (area, lat, lon) in enumerate(AREA_NAMES, start=1)
]

first_names = ["Aarav", "Sita", "Rohan", "Asmita", "Nabin", "Pratiksha", "Bibek", "Sarita", "Kiran", "Anita"]
last_names = ["Shrestha", "Karki", "Thapa", "Gurung", "Rai", "Magar", "Tamang", "KC", "Adhikari", "Bhandari"]

users = [
    {"full_name": "Sujan Admin", "email": "admin@example.com", "phone": "+977-9800000001", "role": "ADMIN", "ward": None, "department": None},
    {"full_name": "Maya Officer", "email": "officer@example.com", "phone": "+977-9800000002", "role": "OFFICER", "ward": "Thankot", "department": None},
    {"full_name": "Ramesh Staff", "email": "staff@example.com", "phone": "+977-9800000003", "role": "STAFF", "ward": "Thankot", "department": "Roads"},
]
for i in range(24):
    users.append({
        "full_name": f"{first_names[i % len(first_names)]} {last_names[(i * 3) % len(last_names)]}",
        "email": f"citizen{i + 1}@example.com",
        "phone": f"+977-981000{i:04d}",
        "role": "CITIZEN",
        "ward": random.choice(AREA_NAMES)[0],
        "department": None,
    })

texts = {
    "Pothole / damaged road": ("Big pothole near the road", "A damaged road section is difficult for cars and pedestrians."),
    "Garbage not collected": ("Garbage pile beside the lane", "Rastriya sadak koshi garbage has not been collected for several days."),
    "Blocked or open drain / manhole": ("Drain blocked near the market", "Khir khana drain is blocked and water has started spreading."),
    "Broken streetlight": ("Streetlight not working", "The streetlight has been off since the monsoon rainfall."),
    "Water leakage": ("Water leakage from a pipeline", "Pahel obibhag pipe is leaking continuously beside the road."),
    "Fallen tree / obstruction": ("Tree branch blocking the lane", "A fallen tree branch is obstructing vehicles and pedestrians."),
    "Other": ("Public issue needs attention", "A civic problem needs municipal review near a residential lane."),
}
statuses = ["SUBMITTED", "UNDER_REVIEW", "NEEDS_INFORMATION", "ASSIGNED", "IN_PROGRESS", "ON_HOLD", "RESOLVED", "CLOSED", "REJECTED", "REOPENED"]
priorities = ["LOW", "MEDIUM", "HIGH"]

now = datetime.now(timezone.utc).replace(hour=12, minute=0, second=0, microsecond=0)
reports = []
assignments = []
history = []
supports = []
notifications = []

for i in range(300):
    category = categories[i % len(categories)]["name"]
    ward = wards[(i * 7) % len(wards)]
    status = statuses[i % len(statuses)]
    title, description = texts[category]
    created = now - timedelta(days=365 - (i * 4) % 365)
    citizen = users[3 + (i % 24)]
    latitude = round(float(ward["latitude"]) + random.uniform(-0.008, 0.008), 6)
    longitude = round(float(ward["longitude"]) + random.uniform(-0.008, 0.008), 6)
    severity = next(item["severity"] for item in categories if item["name"] == category)
    priority = "HIGH" if severity == 3 or i % 17 == 0 else "MEDIUM" if severity == 2 or i % 5 == 0 else "LOW"
    reports.append({
        "ref_code": f"CIV-2026-{i + 1:06d}",
        "citizen_email": citizen["email"],
        "category": category,
        "ward_no": ward["ward_no"],
        "title": f"{title} #{i + 1}",
        "description": f"{description} This is fictional academic sample report {i + 1}.",
        "latitude": latitude,
        "longitude": longitude,
        "address": f"{ward['name']}, Chandragiri Municipality (sample)",
        "status": status,
        "priority": priority,
        "suggested_priority": priority,
        "near_sensitive": i % 9 == 0,
        "created_at": created.isoformat(),
        "updated_at": created.isoformat(),
        "resolved_at": created.isoformat() if status in {"RESOLVED", "CLOSED"} else None,
        "sample": True,
    })
    history.append({
        "ref_code": reports[-1]["ref_code"],
        "old_status": "SUBMITTED",
        "new_status": status,
        "changed_by": "officer@example.com",
        "remark": "Fictional status update from the sample seed.",
        "changed_at": created.isoformat(),
    })
    if status not in {"SUBMITTED", "REJECTED"}:
        assignments.append({
            "ref_code": reports[-1]["ref_code"],
            "department": next(item["department"] for item in categories if item["name"] == category),
            "staff_email": "staff@example.com",
            "assigned_by": "officer@example.com",
            "note": "Fictional assignment for prototype testing.",
            "assigned_at": created.isoformat(),
        })
    if i % 4 == 0:
        supports.append({
            "ref_code": reports[-1]["ref_code"],
            "user_email": users[3 + ((i + 5) % 24)]["email"],
        })
    notifications.append({
        "user_email": citizen["email"],
        "ref_code": reports[-1]["ref_code"],
        "message": f"Sample update for {reports[-1]['ref_code']}",
        "is_read": i % 3 == 0,
    })

duplicates = []
for i in range(0, 300, 25):
    if i + 1 < 300:
        duplicates.append({
            "report_ref": reports[i]["ref_code"],
            "matched_ref": reports[i + 1]["ref_code"],
            "similarity": 0.72,
            "distance_m": 45.0,
            "decision": "PENDING",
            "decided_by": None,
        })

files = {
    "wards.json": wards,
    "departments.json": departments,
    "categories.json": categories,
    "users.json": users,
    "reports.json": reports,
    "assignments.json": assignments,
    "history.json": history,
    "supports.json": supports,
    "duplicates.json": duplicates,
    "notifications.json": notifications,
}
for name, payload in files.items():
    (OUT / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {len(files)} mock JSON files with {len(reports)} reports.")
