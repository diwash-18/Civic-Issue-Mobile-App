# Smart Civic Issue Reporting with Predictive Analytics - Software Requirement Specification

Source: [Civic_Issue_Mobile_SRS.pdf](Civic_Issue_Mobile_SRS.pdf) (29 pages, complete text extraction)

## Page 1

Smart Civic Issue Reporting with
Predictive Analytics
Software Requirement Specification and Project Overview
Mobile Application: React Native, FastAPI, MySQL
TU BCA 8th Semester, Project III
Advanced College of Engineering and Management
Prepared for: Diwash Adhikari
Registration No.: 37602115
Team member: ______________________
Supervisor: ______________________
Version 2.1 (mobile edition), 28 December 2026


## Page 2

Smart Civic Issue Reporting with Predictive Analytics - SRS
2
Table of Contents
41. Project Overview
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 41.1 How to use this document
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 41.2 Objectives
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 41.3 Scope
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 41.4 Assumptions and limitations
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 41.5 One change from the earlier web-based SRS
52. Problem Statement
63. Study of Existing Systems
74. Feasibility Study
85. Technology Stack
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 85.1 Running, opening and testing with Expo Go
96. User Roles and Permissions
107. Features
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 107.1 Must have (MVP)
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 107.2 Should have
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 107.3 Could have (bonus)
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 107.4 Not in this project
118. System Modules
129. Requirements
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 129.1 Functional requirements
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 129.2 Non-functional requirements
1310. Report Life Cycle and Business Rules
1411. System Design
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1411.1 Architecture
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1411.2 Folder structure
1512. Object-Oriented Design
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1512.1 Main classes
1613. Algorithms and Their Working
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1613.1 Algorithm 1: TF-IDF with cosine similarity (duplicate detection)
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1613.2 Algorithm 2: Priority prediction (rules, then Random Forest)
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1613.3 Algorithm 3: DBSCAN (hotspot detection)
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1713.4 Optional: monthly forecast


## Page 3

Smart Civic Issue Reporting with Predictive Analytics - SRS
3
1814. Data Analysis
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1814.1 Data collection and preparation
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1814.2 Dashboard indicators
1915. Database Design
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 1915.1 SQL for the core tables
2116. API Design
2217. UI and UX Design
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2217.1 Design rules
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2217.2 Screens by role
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2217.3 Wireframes
2318. System Workflow
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2318.1 Request flow inside the software
2419. Security and Privacy
2520. Testing
2621. Development Plan
2722. What To Do and What Not To Do
2823. Additional Ideas and Future Enhancements
2924. Deliverables, Viva Preparation and References
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2924.1 Final checklist
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2924.2 Likely viva questions
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2924.3 Glossary
 .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .  . 2924.4 References


## Page 4

Smart Civic Issue Reporting with Predictive Analytics - SRS
4
1. Project Overview
Smart Civic Issue Reporting with Predictive Analytics is a mobile application through which citizens report
local problems (potholes, garbage, broken streetlights, blocked drains, water leakage) with a photo and
location. Municipal staff verify, assign and resolve each report, and citizens follow its progress. The system
also analyses reports to find likely duplicates, suggest priority and show problem hotspots.
1.1 How to use this document
Read sections 1 to 8 before coding, keep sections 9 to 16 open while developing, and use sections 17 to 22
for testing, documentation and viva. "Must" means required, "Should" means do it if time allows, "Could"
means a bonus.
1.2 Objectives
1. Let citizens report a civic issue from a phone in under two minutes.
2. Give every report a reference code and a visible status history.
3. Help officers review, assign and monitor reports in one place.
4. Detect possible duplicate reports and suggest a priority level.
5. Identify geographic hotspots and simple trends to support planning.
6. Demonstrate object-oriented design in both backend and analytics code.
1.3 Scope
In scope Out of scope
Android app; role-based screens; one pilot municipality or a
few wards; photo and GPS reporting; duplicate, priority and
hotspot analysis; in-app notifications
Emergency or police response; payments; official
government integration; iOS store release; image
recognition; live chat; offline maps
1.4 Assumptions and limitations
 Users have a smartphone and internet access. GPS can be inaccurate, so users may adjust the map pin.
 Real municipal data may not be available. Any synthetic data must be clearly labelled as synthetic.
 Algorithm output is advice only. A human officer always makes the decision.
1.5 One change from the earlier web-based SRS
SRS v1.1 (09 December 2026) specified a responsive web app with React.js and no native app. This edition
changes the client to a React Native mobile app, as now planned. Roles, statuses, core tables and safety rules
are carried over. Confirm the change with your supervisor and update the proposal report and slides so that
all documents agree.


## Page 5

Smart Civic Issue Reporting with Predictive Analytics - SRS
5
2. Problem Statement
In many localities citizens report problems by visiting the ward office, phoning, or posting on social media.
These channels make it hard to know whether a complaint was received, who is handling it and when it will
be fixed. Offices receive the same issue many times, decide urgency manually and have little organised data
about where problems keep returning.
Problem Effect Our solution
No single reporting channel Complaints get lost One mobile app with structured form
No tracking Citizens lose trust Reference code, status timeline, notifications
Repeated reports of one issue Wasted staff time Duplicate detection (TF-IDF, cosine, distance)
Urgency judged inconsistently Dangerous issues wait Priority suggestion (rules, then Random Forest)
No view of problem areas Reactive maintenance Hotspot detection (DBSCAN) and dashboard
Unclear responsibility Delays Department assignment with audit history


## Page 6

Smart Civic Issue Reporting with Predictive Analytics - SRS
6
3. Study of Existing Systems
System What is publicly described Idea to take
Nagarik Alert Community reporting with text, location and photos,
with updates from municipality or local organisations;
states it does not connect to police or emergency
responders
Simple photo + location report; clear
"not for emergencies" notice
Hello Sarkar
(gunaso.opmcm.gov.np)
Government grievance channel (toll free 1111, web
portal); portal shows complaint states such as unseen,
processing and solved
Visible status for every complaint;
office-wise statistics
Nagarik App Government services app; includes a "My
Municipality" section
Ward/municipality based structure
Gap our project addresses: a small, ward-level workflow that joins reporting and tracking with explainable
analytics (duplicates, priority, hotspots). Do not claim that existing apps lack these features unless you have
tested them yourself. Hello Sarkar has announced plans for duplicate merging and AI assistance, so describe
your work as a learning prototype, not as the first of its kind.


## Page 7

Smart Civic Issue Reporting with Predictive Analytics - SRS
7
4. Feasibility Study
Type Assessment
Technical All tools are free and widely documented. An ordinary laptop and Android phone are enough.
Economic Near zero cost for development. A Google Maps key needs a billing account; check current free
limits.
Operational Citizens need only basic phone skills. Staff workflow mirrors an office complaint register.
Schedule Possible in about 14 weeks if the Must features are built first.
Legal and ethical Collect only needed data, take consent, hide reporter identity from the public.


## Page 8

Smart Civic Issue Reporting with Predictive Analytics - SRS
8
5. Technology Stack
Layer Choice Purpose
Mobile app React Native with Expo, TypeScript (or
JavaScript); run and tested with Expo Go
One codebase; easy testing on a real phone
Navigation React Navigation Stack and tab navigation by role
Server data Axios + TanStack Query API calls, caching, loading and error states
Forms React Hook Form Validation
Device expo-location, expo-image-picker,
expo-secure-store
GPS, camera/gallery, token storage
Maps react-native-maps Pin and hotspot display
Backend Python, FastAPI, Uvicorn REST API with automatic Swagger docs
Validation / ORM Pydantic, SQLAlchemy 2, Alembic, PyMySQL Schemas, OOP database models, migrations
Security PyJWT, Argon2 or bcrypt hashing Login and authorisation
Analytics scikit-learn, pandas, NumPy, joblib Algorithms and model saving
Database MySQL 8 Relational storage
Tools Git/GitHub, VS Code, Postman, MySQL
Workbench, Figma, pytest
Development, design and testing
Note: remote push notifications need an Expo development build on Android; they do not work in Expo Go.
Build in-app notifications first.
5.1 Running, opening and testing with Expo Go
Project setup: the frontend is React Native (Expo), the backend is Python FastAPI, the database is MySQL,
and the app is opened, run and tested on a real phone with Expo Go during development.
1. Install Node.js, Python, MySQL, and the Expo Go app on the phone.
2. Create the app with npx create-expo-app@latest mobile. If asked for an SDK version, choose the one for
Expo Go. Expo Go supports one SDK version at a time, so the project and the phone app must match.
3. Start MySQL, then run the backend from the backend folder (command below).
4. Find the laptop IP address (ipconfig on Windows) and put it in mobile/.env. Phone and laptop must be
on the same Wi-Fi.
5. In the mobile folder run npx expo start, then scan the QR code with Expo Go (Android) or the Camera
app (iPhone).
# terminal 1 (backend)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
# mobile/.env  (replace with your laptop IP)
EXPO_PUBLIC_API_URL=http://192.168.1.5:8000/api/v1
# terminal 2 (mobile)
npx expo start
 If the app opens but data does not load, open http://LAPTOP-IP:8000/docs in the phone browser and
check the firewall.
 The --tunnel option of Expo does not expose the FastAPI backend.
 Expo Go is only for development and testing. The final installable APK is built separately (for example
with EAS Build), and maps in that build need a Google Maps API key.
 Remote push notifications do not work in Expo Go on Android, so use in-app notifications.


## Page 9

Smart Civic Issue Reporting with Predictive Analytics - SRS
9
6. User Roles and Permissions
Role Who Main responsibility
Citizen Public user Report, track, give feedback
Municipal Officer Ward/municipal staff Verify, prioritise, assign, close
Department Staff Roads, sanitation, water, electricity
team
Do the work and update progress
System Admin Trusted operator Users, wards, departments, categories
Action Citizen Officer Staff Admin
Register self Yes No No No
Create report Yes No No No
View own reports Yes - - -
View all reports No Own ward Assigned only Yes
Change priority / reject / merge No Yes No No
Assign department No Yes No No
Update work progress No Yes Assigned only No
Reopen or close feedback Own only Yes No No
Manage users and master data No No No Yes
View analytics Public summary Yes Limited Yes
The project keeps CITIZEN, OFFICER, DEPARTMENT STAFF and ADMIN as distinct roles. Staff screens are
built after the Officer flow. Only an admin can create officer, staff and admin accounts.


## Page 10

Smart Civic Issue Reporting with Predictive Analytics - SRS
10
7. Features
7.1 Must have (MVP)
 Register, login, logout; role-based access.
 Create report: category, title, description, ward, map location, optional photo.
 Reference code such as CIV-2026-000123, my reports list, status timeline.
 Officer queue with filters, review, priority, assignment and status updates.
 Admin management of users, wards, departments and categories.
 Duplicate suggestions, priority suggestion, basic dashboard.
7.2 Should have
 Hotspot map (DBSCAN), in-app notifications, search, password change, citizen rating after resolution,
"before and after" photos, support ("me too") for an existing report.
7.3 Could have (bonus)
 Nepali language, offline draft, push notifications, monthly forecast, SLA overdue alerts, export to
CSV/PDF, dark mode.
7.4 Not in this project
 Payments, social feed or public comments, live tracking of staff, automatic rejection by AI, deep-learning
image classification, emergency dispatch.


## Page 11

Smart Civic Issue Reporting with Predictive Analytics - SRS
11
8. System Modules
Module Contains Key screens / APIs
1. Authentication Register, login, tokens, profile Login, Register, Profile
2. Reporting Form, photo, location, reference code New Report, /reports
3. Tracking List, detail, timeline, feedback My Reports, Report Detail
4. Officer management Queue, verify, priority, reject, merge Officer Queue
5. Assignment and work Department, staff, progress, evidence Assign, Task List
6. Analytics Duplicate, priority, hotspot, trends Dashboard, Hotspot Map
7. Notification Status change alerts Notification list
8. Administration Users, wards, departments, categories Admin screens
9. Audit and security Logs, permissions, validation Backend middleware and services


## Page 12

Smart Civic Issue Reporting with Predictive Analytics - SRS
12
9. Requirements
9.1 Functional requirements
ID Requirement Priority
FR-01 Citizen can register with name, email/phone and password Must
FR-02 Users can log in and see screens for their role only Must
FR-03 Citizen can submit a report with category, ward, description and location Must
FR-04 Citizen can attach up to 3 photos (JPG/PNG, max 5 MB each) Must
FR-05 System generates a unique reference code Must
FR-06 System shows possible duplicates before and after submission Must
FR-07 System suggests LOW, MEDIUM or HIGH priority Must
FR-08 Officer can filter, verify, request information, reject with reason, or merge Must
FR-09 Officer can assign a department and staff member Must
FR-10 Every status change is saved with user, time and remark Must
FR-11 Citizen can view the timeline and reopen within 7 days of resolution Should
FR-12 Users receive in-app notifications Should
FR-13 Dashboard shows counts, resolution time and trends Must
FR-14 System shows hotspots on a map Should
FR-15 Admin can manage users and master data (deactivate, not delete) Must
9.2 Non-functional requirements
Quality Measurable target
Performance Normal API responses under 2 seconds with 1,000 reports
Usability New user submits a report within 2 minutes without help
Security Hashed passwords, token expiry, role check on every protected API
Reliability Failed upload shows a retry; form data is not lost
Compatibility Android 10 and above (test on at least 2 devices)
Maintainability Layered OOP code, migrations, README, tests
Accessibility Readable text, good contrast, icons with labels, touch targets about 48 dp


## Page 13

Smart Civic Issue Reporting with Predictive Analytics - SRS
13
10. Report Life Cycle and Business Rules
SUBMITTED (citizen sends report)
UNDER_REVIEW (officer checks)
ASSIGNED (department chosen)
IN_PROGRESS (work started)
RESOLVED (staff adds proof)
CLOSED (confirmed, or 7 days with no objection)
Figure: Normal status path
From Allowed next status By
SUBMITTED UNDER_REVIEW Officer
UNDER_REVIEW NEEDS_INFORMATION, ASSIGNED, REJECTED Officer
NEEDS_INFORMATION UNDER_REVIEW (after citizen replies), REJECTED Citizen / Officer
ASSIGNED IN_PROGRESS, ON_HOLD Staff / Officer
IN_PROGRESS ON_HOLD, RESOLVED Staff / Officer
ON_HOLD IN_PROGRESS Staff / Officer
RESOLVED CLOSED, REOPENED Citizen / Officer / system
REOPENED UNDER_REVIEW Officer
 Any other transition is refused by the server, not only hidden in the app.
 Rejection and ON_HOLD need a reason. RESOLVED needs a remark, ideally a photo.
 Reports are never hard deleted. A duplicate is linked to the original and closed with a remark.
 A citizen can submit at most 10 reports per day, to limit spam.


## Page 14

Smart Civic Issue Reporting with Predictive Analytics - SRS
14
11. System Design
11.1 Architecture
React Native app (Citizen / Officer / Staff / Admin screens)
FastAPI routers  (HTTPS, JSON, JWT)
Service layer: business rules
Repository layer: SQLAlchemy
MySQL database
Analytics classes
(scikit-learn)
Photo storage
(server folder)
The app never connects to MySQL directly. Routers only receive requests, services hold rules, repositories
hold queries, and analytics classes are called by services.
11.2 Folder structure
backend/                          mobile/
  app/                              src/
    main.py                           api/          (axios client, services)
    core/        config, security     auth/         (context, secure store)
    models/      ORM classes          navigation/   (per-role navigators)
    schemas/     Pydantic             screens/citizen|officer|staff|admin
    repositories/                     components/
    services/                         hooks/
    routers/                          theme/
    analytics/   base, duplicate,     utils/
                 priority, hotspot  docs/  diagrams, SRS, test report
  alembic/   tests/   uploads/


## Page 15

Smart Civic Issue Reporting with Predictive Analytics - SRS
15
12. Object-Oriented Design
OOP concept Where to show it
Encapsulation ReportService controls status changes; the model file is private inside PriorityClassifier
Abstraction Abstract Analyzer and Repository base classes
Inheritance DuplicateDetector, HotspotDetector extend Analyzer; UserRepository extends BaseRepository
Polymorphism RulePriority and ForestPriority both implement predict()
Composition ReportService holds a repository, a detector and a priority strategy
12.1 Main classes
Class Important attributes Important methods
User id, name, role, ward_id, is_active verify_password()
CivicReport ref_code, category, location, status, priority can_move_to(status)
ReportService repo, detector, priority, notifier create(), change_status(), assign()
BaseRepository session, model get(), add(), list()
DuplicateDetector threshold, radius_m find(report, candidates)
PriorityStrategy - predict(report)
HotspotDetector eps_m, min_samples cluster(reports)
NotificationService repo notify(user, message)
from abc import ABC, abstractmethod
class PriorityStrategy(ABC):
    @abstractmethod
    def predict(self, report) -> str: ...
class RulePriority(PriorityStrategy):
    def predict(self, report) -> str:
        score = report.severity + min(report.supporters, 3)
        score += 3 if report.near_sensitive_place else 0
        return "HIGH" if score >= 6 else "MEDIUM" if score >= 3 else "LOW"
class ForestPriority(PriorityStrategy):
    def __init__(self, model, extractor):
        self._model, self._extractor = model, extractor
    def predict(self, report) -> str:
        return self._model.predict([self._extractor(report)])[0]
class ReportService:
    def __init__(self, repo, detector, priority: PriorityStrategy):
        self.repo, self.detector, self.priority = repo, detector, priority


## Page 16

Smart Civic Issue Reporting with Predictive Analytics - SRS
16
13. Algorithms and Their Working
Three algorithms are planned. The first two are Must; DBSCAN is strongly recommended because it gives
the project its spatial analysis. Ask your supervisor whether the core algorithms must be coded from scratch.
If yes, write TF-IDF, cosine similarity and DBSCAN yourself and compare results with scikit-learn.
13.1 Algorithm 1: TF-IDF with cosine similarity (duplicate detection)
1. Select candidates: same category, still open, created in the last 30 days, within 200 m.
2. Clean text: lowercase, remove punctuation and extra spaces. Join title and description.
3. Convert texts to TF-IDF vectors. Character n-grams (3 to 5) help with Romanised Nepali and
Devanagari mixed text.
4. Compute cosine similarity between the new report and each candidate.
5. Show candidates above a threshold (start at 0.40, then tune), best 3 first. Officer decides.
tf(t,d)   = count of term t in document d
idf(t)    = ln((1 + N) / (1 + df(t))) + 1
weight    = tf * idf
cos(A,B)  = (A . B) / (|A| * |B|)
distance  = haversine(lat1, lon1, lat2, lon2)
Worked example (whole words, for easy hand calculation):
Report Text Similarity with A
A (new) big pothole near school gate 1.00
B pothole in front of school gate 0.44
C streetlight not working near temple 0.15
With a 0.40 threshold, B is suggested and C is not. The threshold is a starting value and must be tested on
labelled pairs.
13.2 Algorithm 2: Priority prediction (rules, then Random Forest)
Stage 1, rule based (works with no data): score = category severity (1 to 3) + number of supporters
(maximum 3) + 3 if near a school, hospital or main road. Score 6 or more is HIGH, 3 to 5 is MEDIUM,
otherwise LOW. Example: open manhole (3) + 2 supporters + near school (3) = 8, so HIGH.
Stage 2, Random Forest (when enough officer-labelled reports exist):
1. Features: category, ward, supporters, near sensitive place, reopen count, keyword flags (danger,
accident, flood), hour and month.
2. Target: the final priority chosen by the officer.
3. Split data 80/20 (stratified). Each tree trains on a random sample of rows and considers random features
at each split, using Gini = 1 - sum(p_i squared).
4. All trees vote; the majority class is the prediction.
5. Evaluate with accuracy, precision, recall, F1 and a confusion matrix. Give most attention to recall of
HIGH.
6. Save the model with joblib and load it in ForestPriority. Keep rules as fallback.
13.3 Algorithm 3: DBSCAN (hotspot detection)
DBSCAN groups points that are dense in space and does not need the number of clusters in advance.
1. Input: latitude and longitude of valid (not rejected, not duplicate) reports in a chosen period.
2. Parameters to start with: eps = 100 m, min_samples = 5.
3. A core point has at least min_samples points (including itself) within eps.


## Page 17

Smart Civic Issue Reporting with Predictive Analytics - SRS
17
4. Expand a cluster from each unvisited core point through neighbouring core points; add border points.
5. Points in no cluster are noise. Show each cluster centre, size and main category on the map.
X = numpy.radians(coords)            # [[lat, lon], ...]
model = DBSCAN(eps=100/6371000, min_samples=5,
               metric="haversine", algorithm="ball_tree")
labels = model.fit_predict(X)        # -1 means noise
13.4 Optional: monthly forecast
For the next month, start with a 3-month moving average: forecast = (M1 + M2 + M3) / 3. Example: 40, 52
and 46 reports give 46. Try ARIMA only if you have a long, regular history. Hotspots describe the past; only
priority prediction and forecasting are predictive, so state this honestly in the viva.


## Page 18

Smart Civic Issue Reporting with Predictive Analytics - SRS
18
14. Data Analysis
14.1 Data collection and preparation
 Sources: reports created in the app, a small field survey with permission, and clearly labelled synthetic
data for testing.
 Aim for a few hundred labelled reports for a demonstration; more is better. Report the exact number used.
 Clean: remove empty or test entries, validate coordinates, fix category names, remove personal details
from text.
 Label priority and duplicate pairs using written rules so both team members label the same way.
14.2 Dashboard indicators
Indicator Calculation Chart
Reports by category and ward COUNT grouped Bar
Status distribution COUNT by status Bar or pie
Average resolution time resolved_at - created_at Number
Resolution rate resolved / total valid x 100 Number
Monthly trend COUNT by month Line
Overdue reports past due_at and not resolved List
Hotspots DBSCAN clusters Map


## Page 19

Smart Civic Issue Reporting with Predictive Analytics - SRS
19
15. Database Design
Relationships: a ward has many users and reports; a category has many reports; a report has many
attachments, assignments, history rows and supporters; a department has many users and assignments.
report_duplicates links two reports. All names use snake_case; all times are stored in UTC and shown in
Nepal time (UTC+5:45).
Table Columns (PK primary key, FK foreign key, UQ unique)
wards id PK, municipality, ward_no, name; UQ(municipality, ward_no)
departments id PK, name UQ, contact, is_active
users id PK, full_name, email UQ, phone UQ, password_hash, role, ward_id FK, department_id
FK, is_active, created_at
issue_categories id PK, name UQ, severity 1-3, department_id FK, sla_hours, is_active
civic_reports id PK, ref_code UQ, citizen_id FK, category_id FK, ward_id FK, title, description, latitude,
longitude, address, status, priority, suggested_priority, near_sensitive, due_at, created_at,
updated_at, resolved_at
report_attachments id PK, report_id FK, uploaded_by FK, file_path, mime_type, size_bytes, kind
(BEFORE/AFTER), created_at
report_assignments id PK, report_id FK, department_id FK, staff_id FK, assigned_by FK, note, assigned_at,
ended_at
report_status_history id PK, report_id FK, old_status, new_status, changed_by FK, remark, changed_at
report_duplicates id PK, report_id FK, matched_id FK, similarity, distance_m, decision, decided_by FK;
UQ(report_id, matched_id)
report_supports (new) report_id FK, user_id FK, created_at; PK(report_id, user_id)
notifications id PK, user_id FK, report_id FK, message, is_read, created_at
audit_logs id PK, user_id FK, action, entity, entity_id, details, created_at
refresh_tokens (new) id PK, user_id FK, token_hash UQ, expires_at, revoked_at
hotspots (new) id PK, center_lat, center_lon, report_count, top_category_id FK, period_from, period_to,
created_at
15.1 SQL for the core tables
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20) UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('CITIZEN','OFFICER','STAFF','ADMIN') NOT NULL DEFAULT 'CITIZEN',
  ward_id INT NULL, department_id INT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (ward_id) REFERENCES wards(id),
  FOREIGN KEY (department_id) REFERENCES departments(id));
CREATE TABLE civic_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ref_code VARCHAR(20) NOT NULL UNIQUE,
  citizen_id INT NOT NULL, category_id INT NOT NULL, ward_id INT NOT NULL,
  title VARCHAR(150) NOT NULL, description TEXT NOT NULL,
  latitude DECIMAL(9,6) NOT NULL, longitude DECIMAL(9,6) NOT NULL,
  address VARCHAR(255),
  status ENUM('SUBMITTED','UNDER_REVIEW','NEEDS_INFORMATION','ASSIGNED',
    'IN_PROGRESS','ON_HOLD','RESOLVED','CLOSED','REJECTED','REOPENED')
    NOT NULL DEFAULT 'SUBMITTED',
  priority ENUM('LOW','MEDIUM','HIGH'),
  suggested_priority ENUM('LOW','MEDIUM','HIGH'),
  near_sensitive BOOLEAN NOT NULL DEFAULT FALSE,


## Page 20

Smart Civic Issue Reporting with Predictive Analytics - SRS
20
  due_at DATETIME, resolved_at DATETIME,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
    ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (citizen_id) REFERENCES users(id),
  FOREIGN KEY (category_id) REFERENCES issue_categories(id),
  FOREIGN KEY (ward_id) REFERENCES wards(id),
  INDEX idx_queue (ward_id, status, priority),
  INDEX idx_dup (category_id, created_at));
Create wards, departments and issue_categories before these two tables. Use Alembic migrations. Normalise
to 3NF, use transactions when a status change writes history and a notification, store photo paths rather than
image blobs, and back up with mysqldump before every demonstration.
Seed category Severity Department
Pothole / damaged road 2 Roads
Garbage not collected 2 Sanitation
Blocked or open drain / manhole 3 Drainage
Broken streetlight 1 Electricity
Water leakage 2 Water
Fallen tree / obstruction 3 Public works
Other 1 Officer decides


## Page 21

Smart Civic Issue Reporting with Predictive Analytics - SRS
21
16. API Design
Base path /api/v1. JSON requests (multipart for photos). Protected calls send Authorization: Bearer <token>.
Method and path Use Role
POST /auth/register Citizen sign up Public
POST /auth/login, /auth/refresh, /auth/logout Session Public / user
GET, PATCH /users/me Profile All
GET /wards, /categories Form lists All
POST /reports/check-duplicates Similar reports before submit Citizen
POST /reports Create report Citizen
POST /reports/{id}/attachments Upload photo Owner / staff
GET /reports?status&ward&category&page Filtered list By role
GET /reports/{id} Detail and timeline By role
POST /reports/{id}/support Me too Citizen
PATCH /reports/{id}/status Change status By rule
PATCH /reports/{id}/priority Override priority Officer
POST /reports/{id}/assign Assign Officer
PATCH /duplicates/{id} Confirm or dismiss Officer
GET /notifications, PATCH /notifications/{id} Alerts All
GET /analytics/summary, /trends, /hotspots Dashboard Officer / admin
POST /admin/users, /admin/departments ... Management Admin
POST /api/v1/reports
{ "category_id": 1, "ward_id": 3, "title": "Big pothole",
  "description": "Big pothole near school gate",
  "latitude": 27.700000, "longitude": 85.320000 }
201 Created
{ "id": 123, "ref_code": "CIV-2026-000123", "status": "SUBMITTED",
  "suggested_priority": "HIGH", "possible_duplicates": [] }
Code Meaning
200 / 201 Success / created
400 / 422 Bad request / validation error
401 / 403 Not logged in / not allowed
404 / 409 Not found / conflict such as duplicate email or invalid transition
413 / 429 File too large / too many requests
500 Server error; never show internal details


## Page 22

Smart Civic Issue Reporting with Predictive Analytics - SRS
22
17. UI and UX Design
17.1 Design rules
Item Guideline
Colours Primary #14365C, success #2E7D32, warning #ED6C02, danger #C62828, background #F5F7FA
Status display Colour plus text label, never colour alone
Layout 8 dp spacing grid, cards for lists, one main button per screen
Forms Labels above fields, errors beside the field, keep input after failure
States Every list needs loading, empty, error and retry states
Permissions Ask for camera/location only when needed; allow manual pin if refused
17.2 Screens by role
Role Screens and bottom tabs
Common Splash, Login, Register, Profile, Notifications
Citizen Tabs: Home, My Reports, Report (+), Alerts, Profile. Also category, form, map picker, duplicate
check, detail, feedback
Officer Tabs: Dashboard, Queue, Map, Profile. Also detail, assign, reject, duplicate compare
Staff Tabs: My Tasks, History, Profile. Also task detail, progress update, proof photo
Admin Users, Departments, Wards, Categories
17.3 Wireframes
Citizen Home
+ Report an Issue
My report: Pothole
IN PROGRESS
My report: Drain
SUBMITTED
Home | Reports | Profile
New Report
Category
Title
Description
Map pin / Ward
Add photo
SUBMIT
Officer Detail
Photo
Ref, ward, status
Suggested: HIGH
2 possible duplicates
Assign department
Update status
UX flow for reporting: tap Report, choose category, add photo, confirm location, describe, check similar
reports, then support an existing one or submit, and finally see the reference code.


## Page 23

Smart Civic Issue Reporting with Predictive Analytics - SRS
23
18. System Workflow
1. Citizen logs in and fills the report form
2. App validates input and calls the duplicate check
3. Citizen supports an existing report or submits a new one
4. API saves report, photo and history; suggests priority
5. Officer verifies, sets priority and assigns a department
6. Staff works, updates progress and uploads proof
7. Citizen is notified, then confirms or reopens
8. Data feeds dashboard, hotspots and model training
Figure: End-to-end workflow
18.1 Request flow inside the software
Screen -> API service (axios) -> Router -> auth and role check
  -> Pydantic validation -> Service (rules, algorithms)
  -> Repository -> MySQL -> JSON response -> screen updates


## Page 24

Smart Civic Issue Reporting with Predictive Analytics - SRS
24
19. Security and Privacy
 Hash passwords; never store or log plain passwords. Short access token, revocable refresh token, stored in
secure store.
 Check role and ownership on the server for every request (prevents one user reading another's report).
 Validate all input; use ORM or parameterised queries against SQL injection.
 Check real file type and size; rename uploaded files; serve them only to permitted users; remove photo
location metadata.
 Keep reporter name and phone hidden from public and department views unless needed.
 Keep secrets in .env and out of Git. Use HTTPS when deployed. Rate limit login and report creation.
 Show a consent notice and a clear message that the app is not for emergencies.


## Page 25

Smart Civic Issue Reporting with Predictive Analytics - SRS
25
20. Testing
ID Test case Expected result
TC-01 Register with existing email 409 and clear message
TC-02 Wrong password 401, no detail on which field
TC-03 Submit report without location Validation error, data kept
TC-04 Upload 8 MB or non-image file Rejected
TC-05 Citizen opens another citizen's report 403 or 404
TC-06 SUBMITTED changed directly to RESOLVED Refused (409)
TC-07 Two similar reports 50 m apart Duplicate suggested
TC-08 Similar text 5 km apart Not suggested
TC-09 Open manhole near school HIGH suggested
TC-10 Five nearby points plus one far point One cluster, one noise
TC-11 No internet on submit Error and retry
TC-12 Officer assigns department History and notification created
Also do unit tests (pytest) for services and algorithms, integration tests for APIs, manual testing on real
phones, and user testing with 5 to 10 people. Record actual results, including failures.


## Page 26

Smart Civic Issue Reporting with Predictive Analytics - SRS
26
21. Development Plan
Week Work Output
1-2 Confirm scope, diagrams (use case, class, ER, DFD, sequence), Figma
screens
Approved design
3 Repository, FastAPI and Expo setup, database, migrations, seed data Running skeleton
4 Authentication and roles Login works on phone
5-6 Report form, photo, location, list and detail Citizen module
7-8 Officer queue, assignment, status rules, staff screens, admin Full workflow
9 Duplicate detection and rule priority Algorithms 1 and 2
10 Data set, Random Forest, DBSCAN Evaluation results
11 Dashboard, maps, notifications Analytics
12 Testing and bug fixing Test report
13-14 Documentation, APK build, slides, rehearsal Submission
Suggested split for two members: one leads mobile screens and UI; the other leads backend and database.
Share algorithms, testing and documentation so both can explain everything.


## Page 27

Smart Civic Issue Reporting with Predictive Analytics - SRS
27
22. What To Do and What Not To Do
Do Do not
Finish one complete flow (report to resolved) early Build every screen before connecting any API
Commit to Git daily with clear messages Keep the only copy on one laptop
Design database and API before screens Change table structure by hand without migrations
Put rules in service classes Write SQL or business logic inside routers or screens
Keep the officer as final decision maker Auto-reject or auto-merge using an algorithm
State data size and source honestly Invent accuracy figures or present synthetic data as real
Test on a real phone over Wi-Fi (use laptop IP) Call "localhost" from the phone and expect the laptop
Use .env for keys Upload passwords or API keys to GitHub
Freeze scope after week 2 Add chat, payments or deep learning at the end
Follow TU format and IEEE references Copy text or code you cannot explain


## Page 28

Smart Civic Issue Reporting with Predictive Analytics - SRS
28
23. Additional Ideas and Future Enhancements
 QR code on streetlights or bins to fill location automatically.
 SMS or voice reporting for people without smartphones.
 Ward-wise public transparency page showing resolution rates, with no personal data.
 Escalation to a senior officer when the SLA time is exceeded.
 Nepali and English interface, Bikram Sambat date display.
 Image-based category suggestion, offline sync and government portal integration (future only).


## Page 29

Smart Civic Issue Reporting with Predictive Analytics - SRS
29
24. Deliverables, Viva Preparation and References
24.1 Final checklist
 Source code with README, SQL or migration files and seed data.
 APK, API documentation (Swagger), diagrams, test report, final report, slides and demo accounts for all
four roles.
24.2 Likely viva questions
Question Short answer
Why TF-IDF and cosine? Simple, explainable, works with little data; compares direction of text vectors
regardless of length
Why Random Forest? Handles mixed features and reduces overfitting compared with one tree
Why DBSCAN, not K-Means? No need to choose cluster count; handles noise and irregular shapes
Where is OOP? Show abstract classes, strategy pattern and services
What if the model is wrong? Officer overrides; correction is stored for retraining
Main limitation? Limited real data; word overlap misses different wording for the same issue
24.3 Glossary
Term Meaning
API Interface through which the app talks to the server
JWT Signed token proving a logged-in user
ORM Maps Python classes to database tables
SLA Target time to resolve a category of issue
MVP Smallest complete version that works
24.4 References
[1] Nagarik Alert, App Store listing. [Online]. Available: https://apps.apple.com/us/app/id6752286035
[2] Office of the Prime Minister and Council of Ministers, "Hello Sarkar." [Online]. Available:
https://gunaso.opmcm.gov.np/en
[3] M. Ester, H.-P. Kriegel, J. Sander, and X. Xu, "A density-based algorithm for discovering clusters in
large spatial databases with noise," in Proc. KDD, 1996, pp. 226-231.
[4] L. Breiman, "Random forests," Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.
[5] G. Salton and C. Buckley, "Term-weighting approaches in automatic text retrieval," Information
Processing and Management, vol. 24, no. 5, pp. 513-523, 1988.
[6] FastAPI, React Native, Expo, scikit-learn and MySQL official documentation.
