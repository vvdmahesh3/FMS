# 🎓 FMS — Faculty Management System

> A role-based, multi-level web application for managing faculty, students, and departmental workflows in educational institutions.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.0-green?logo=flask&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red?logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Local-lightgrey?logo=sqlite&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Production-blue?logo=postgresql&logoColor=white)
![Status](https://img.shields.io/badge/Core_System-~80%25_Complete-orange)

---

## 📖 About

FMS is a **three-level hierarchical system** where:

- **HOD** (Head of Department) — Oversees the department, approves faculty, monitors activities
- **Faculty** (Class Teachers) — Manage student data for their assigned section, request cross-section access
- **Students** — View their profile and academic data (read-only access)

The system enforces a **permission-controlled workflow** — nothing happens without proper authorization. Faculty can't operate until HOD approves them. Students can't access data until faculty uploads or approves them. Every action is audit-logged with IP tracking.

---

## 🛠️ Tech Stack

### Backend
| Technology | Version | Purpose |
|-----------|---------|---------|
| Python | 3.x | Core language |
| Flask | 3.1.0 | Web framework with blueprint architecture |
| Flask-SQLAlchemy | 3.1.1 | ORM for database operations |
| SQLAlchemy | 2.0.45 | Database engine & query builder |
| Flask-WTF | 1.2.2 | CSRF protection & form validation |
| Werkzeug | Built-in | Password hashing (PBKDF2-SHA256) |
| Pandas | Latest | CSV/Excel data processing |
| OpenPyXL | Latest | Excel (.xlsx) file parsing |
| ReportLab | Latest | PDF generation *(planned)* |

### Database
| Technology | Usage |
|-----------|-------|
| SQLite | Local development (zero-config, file-based) |
| PostgreSQL | Production deployment (via `psycopg2-binary`) |

### Frontend
| Technology | Details |
|-----------|---------|
| HTML5 | Semantic markup, 26+ template pages |
| CSS3 | ~50KB custom styling — dark theme, glassmorphism, gradients, animations |
| Vanilla JS | Modal systems, dynamic content, onboarding animations |

### Deployment
| Tool | Purpose |
|------|---------|
| Gunicorn | Production WSGI server (Linux) |
| Waitress | Development WSGI server (Windows) |
| Procfile | Heroku/Render/Railway deployment config |
| Git | Version control |

---

## 📁 Project Structure

```
FMS/
├── config.py                    → App configuration (DB, secrets, uploads)
├── run.py                       → Entry point
├── requirements.txt             → Production dependencies
├── Procfile                     → Deployment config
│
├── app/
│   ├── __init__.py              → Flask App Factory (14 blueprints)
│   │
│   ├── models/                  → DATABASE LAYER (14 models)
│   │   ├── faculty.py           → ✅ Faculty with approval workflow
│   │   ├── student.py           → ✅ Student with PIN-based auth
│   │   ├── hod.py               → ✅ HOD with access code system
│   │   ├── notification.py      → ✅ Multi-role notifications
│   │   ├── cross_section_request.py → ✅ Cross-section access control
│   │   ├── audit_log.py         → ✅ Action logging
│   │   ├── attendance.py        → 🚧 Model ready, feature in progress
│   │   ├── assignment.py        → 🚧 Model ready, feature in progress
│   │   ├── discussion.py        → 🚧 Model ready, feature in progress
│   │   ├── exam.py              → 🚧 Model ready, feature in progress
│   │   ├── event.py             → 🚧 Model ready, feature in progress
│   │   ├── resource.py          → 🚧 Model ready, feature in progress
│   │   └── faculty_assist.py    → 🚧 Model ready, feature in progress
│   │
│   ├── routes/                  → BUSINESS LOGIC (14 route files)
│   │   ├── auth_routes.py       → ✅ Entry page, HOD login/onboarding
│   │   ├── faculty_auth.py      → ✅ Faculty register/login
│   │   ├── faculty_routes.py    → ✅ Upload, student mgmt, cross-section
│   │   ├── student_auth.py      → ✅ Student login/register
│   │   ├── central_dashboard_routes.py → ✅ Dashboards + HOD actions
│   │   ├── notification_routes.py     → ✅ Notification APIs
│   │   ├── attendance_routes.py       → 🚧 Scaffolded
│   │   ├── assignment_routes.py       → 🚧 Scaffolded
│   │   ├── discussion_routes.py       → 🚧 Scaffolded
│   │   ├── progress_routes.py         → 🚧 Scaffolded
│   │   ├── faculty_assist_routes.py   → 🚧 Scaffolded
│   │   ├── exam_routes.py             → 🚧 Scaffolded
│   │   ├── resource_routes.py         → 🚧 Scaffolded
│   │   └── event_routes.py            → 🚧 Scaffolded
│   │
│   ├── utils/                   → SERVICE LAYER
│   │   ├── role_context.py      → ✅ Permission matrix (3 roles, 30+ keys)
│   │   ├── access_control.py    → ✅ @require_role decorator
│   │   ├── notification_service.py → ✅ 12 notification templates
│   │   ├── student_parser.py    → ✅ CSV/XLSX smart parser
│   │   └── audit.py             → ✅ Audit logging service
│   │
│   ├── templates/               → PRESENTATION (26+ HTML pages)
│   │   ├── base.html            → ✅ Base template
│   │   ├── auth/                → ✅ 11 auth pages (gateways, logins, registers)
│   │   ├── dashboard/           → ✅ 4 dashboards (HOD, Faculty, Student, cross-section)
│   │   └── [feature dirs]       → 🚧 Templates for feature modules
│   │
│   └── static/
│       ├── css/ (2 files, ~50KB) → ✅ Premium dark-themed styling
│       ├── js/ (2 files, ~11KB)  → ✅ Auth animations + smooth transitions
│       └── images/
│
└── instance/
    └── fms.db                   → SQLite database (auto-created)
```

**Legend:** ✅ = Fully built & working | 🔧 = Partially done | 🚧 = Scaffolded / Not yet fully developed

---

## ⚙️ Core Features & Development Status

### ✅ Fully Implemented

#### 1. HOD Onboarding & Authentication
- HOD visits `/hod/onboarding` → enters department info → system **auto-generates a unique access code**
- Access code format: `{FirstName[:2]}{LastName[:1]}-{DeptInitials}-{Sections}-{Random3}`
- HOD uses this access code as their login credential
- Duplicate department initialization prevented
- Audit logged

#### 2. Faculty Registration → HOD Approval Pipeline
- Faculty registers at `/faculty/gateway` → created with `approved = False`
- System auto-generates Faculty ID in format: `{NAME[:3]}-{DEPT}-{YEAR}-{SEQ}`
- HOD(s) of the same department receive automated notification
- HOD can **approve** (sets `approved=True`, `approved_at`, `approved_by`) or **reject** (notifies + deletes record)
- Faculty gets notification on approval/rejection
- Faculty **cannot login** until HOD approves — login blocked with clear message

#### 3. Student Data Upload & Smart Parsing
- Faculty uploads CSV/XLSX at `/faculty/upload`
- Smart parser (`student_parser.py`) features:
  - Auto-detects header row (scans first 15 rows)
  - Case-insensitive alias resolution ('PIN', 'Roll No', 'Enrollment' → all mapped)
  - Validates mandatory fields (PIN + Name)
  - Skips duplicate PINs
  - Enforces 1000-row limit per upload
- Creates student profiles with temporary passwords (`must_change_password = True`)
- Sends notification to each student: *"Your profile has been created — login to complete it"*
- Updates faculty's `has_uploaded_students` flag and `last_upload_at` timestamp

#### 4. Student Login & Manual Registration
- **Path 1 — Faculty-uploaded students:** Login with PIN + temp password
- **Path 2 — Manual registration:** Student fills form → matched to faculty by `(department, section)` → created as `is_pending = True` → faculty notified → faculty approves/rejects
- Status checks: `is_pending`, `is_active`, `is_registered`, password validation

#### 5. Cross-Section Access Workflow
- Faculty A sends data access request to Faculty B → `CrossSectionRequest` created
- Faculty B approves/rejects → both requester and **HOD get notified**
- If approved → Faculty A can view Faculty B's students **read-only** at `/faculty/view-section/<id>`
- Duplicate requests prevented via `UniqueConstraint`
- Full audit trail maintained

#### 6. Notification System (Backend)
- 12 pre-built notification templates covering all workflows
- Multi-role targeting (`recipient_role` + `recipient_id`)
- Categories: `approval`, `assignment`, `upload`, `cross_section`, `profile`, `system`
- 4 REST API endpoints:
  - `GET /api/notifications` — fetch user's notifications
  - `POST /api/notifications/<id>/read` — mark as read
  - `POST /api/notifications/read-all` — mark all as read
  - `GET /api/notifications/count` — get unread count
- Read-tracking with timestamps, action URLs for one-click navigation

#### 7. Permission Matrix
- 3 roles × 30+ permission keys defined in `role_context.py`
- `@require_role` decorator enforces access on protected routes
- Feature flags for all 11 planned modules pre-defined
- Students are **strictly read-only** — cannot edit, upload, or modify data

#### 8. Audit Logging
- All critical actions logged (logins, approvals, uploads, cross-section actions)
- Captures: action type, role, user ID, IP address, timestamp
- Stored in `AuditLog` model

#### 9. Frontend & UI
- Premium dark-themed aesthetic with glassmorphism, gradients, and micro-animations
- Role-specific login gateways with unique animated elements
- 3 tailored dashboards (HOD, Faculty, Student)
- 26+ HTML templates, ~50KB custom CSS, ~11KB JavaScript
- Responsive design

#### 10. Database Design
- 14 models with proper relationships, constraints, and indexes
- `UniqueConstraint` on department+section (prevents duplicate assignments)
- Composite index on `(pin_number, faculty_id)` for fast student lookups
- Foreign key relationships between Faculty ↔ Student

#### 11. Deployment Configuration
- `Procfile` for Gunicorn (Heroku/Render/Railway ready)
- `config.py` handles `postgres://` → `postgresql://` URL conversion automatically
- SQLite threading safety configured for Waitress/Gunicorn
- Environment variable support for secrets and database URL

---

### 🔧 Partially Implemented

| Feature | What's Done | What's Remaining |
|---------|-------------|-----------------|
| **Notification UI in Dashboards** | Backend API fully works, `notif_count` passed to templates | 🔧 Frontend bell icon/dropdown to display notifications not yet wired up |
| **Student Password Reset** | `must_change_password` flag exists, login detects it | 🔧 No password reset page/route built yet |
| **Student Profile Completion** | `complete_profile` permission defined, template directory exists | 🔧 No profile completion route or page built yet |
| **Upload Reminder** | `notify_faculty_upload_reminder()` function built | 🔧 Never triggered — needs check in login/dashboard route |
| **HOD Section Assignment** | Faculty self-selects section during registration | 🔧 HOD should confirm/assign section during approval step |
| **Error Handling** | Basic flash messages on routes | 🔧 No global 404/500/CSRF error page handlers |
| **Session Management** | Session-based auth works | 🔧 No session timeout — sessions persist until manual logout |

---

### 🚧 Not Yet Fully Developed — 11 Feature Modules

> These modules have their **database models and route blueprints scaffolded** and registered in the app factory, but the full backend logic and frontend interfaces are not yet implemented.

| # | Module | Model | Route | Status |
|---|--------|-------|-------|--------|
| 1 | **AutoForm** — Automated student data collection | — | — | 🚧 Permission flag defined |
| 2 | **AttendEase** — Attendance management | 🚧 `attendance.py` | 🚧 `attendance_routes.py` | 🚧 Scaffolded |
| 3 | **AssignCheck** — Assignment submission & grading | 🚧 `assignment.py` | 🚧 `assignment_routes.py` | 🚧 Scaffolded |
| 4 | **ProfileHub** — Student profile management | — | — | 🚧 Permission flag defined |
| 5 | **FacultyAssist** — Faculty task management | 🚧 `faculty_assist.py` | 🚧 `faculty_assist_routes.py` | 🚧 Scaffolded |
| 6 | **NotifyBoard** — Enhanced notification center | — | — | 🚧 Core notification system built |
| 7 | **DocuVault** — Document management & sharing | 🚧 `resource.py` | 🚧 `resource_routes.py` | 🚧 Scaffolded |
| 8 | **ExamScheduler** — Exam timetable management | 🚧 `exam.py` | 🚧 `exam_routes.py` | 🚧 Scaffolded |
| 9 | **DiscussionRoom** — Faculty-student discussions | 🚧 `discussion.py` | 🚧 `discussion_routes.py` | 🚧 Scaffolded |
| 10 | **EventPlanner** — Academic event management | 🚧 `event.py` | 🚧 `event_routes.py` | 🚧 Scaffolded |
| 11 | **ProcessReport** — Performance analytics | — | 🚧 `progress_routes.py` | 🚧 Scaffolded |

---

## 📊 Completion Status

| Area | Status | Completion |
|------|--------|-----------|
| Database Models (6 core) | ✅ Complete | **95%** |
| Database Models (8 feature) | 🚧 Scaffolded | **Models exist, logic pending** |
| Authentication & Registration | ✅ Working | **90%** |
| HOD Workflow | ✅ Working | **75%** |
| Faculty Workflow | ✅ Working | **85%** |
| Student Workflow | ✅ Working | **70%** |
| Notification System | ✅ Backend / 🔧 Frontend | **85%** |
| Permission Matrix | ✅ Complete | **95%** |
| Cross-Section Access | ✅ Complete | **95%** |
| Audit Logging | ✅ Complete | **95%** |
| Frontend Templates (core) | ✅ Complete | **85%** |
| CSS/Styling | ✅ Complete | **90%** |
| 11 Feature Modules | 🚧 Not yet fully developed | **Scaffolded** |
| Security Hardening | 🔧 Partial | **65%** |
| Deployment Config | ✅ Ready | **90%** |

```
Core System (excl. feature modules):  ████████████████████░░░░  ~80%
Full System (incl. feature modules):  ████████████░░░░░░░░░░░░  ~45%
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/FMS.git
cd FMS

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running Locally

```bash
# Development (Windows)
waitress-serve --host=127.0.0.1 --port=5000 run:app

# Development (Linux/Mac)
gunicorn run:app --bind 0.0.0.0:5000

# Or using Flask directly
python run.py
```

Then open `http://127.0.0.1:5000` in your browser.

### Production Deployment

The app is configured for deployment on **Heroku / Render / Railway**:

1. Set environment variables:
   - `DATABASE_URL` — PostgreSQL connection string
   - `SECRET_KEY` — Application secret key
   - `WTF_CSRF_SECRET_KEY` — CSRF secret key

2. The `Procfile` handles the rest:
   ```
   web: gunicorn run:app
   ```

---

## 🔐 Security Features

| Feature | Status |
|---------|--------|
| CSRF Protection (Flask-WTF) | ✅ Enabled globally |
| Password Hashing (PBKDF2-SHA256) | ✅ All passwords hashed |
| Role-Based Access Control | ✅ `@require_role` decorator |
| Approval-Based Workflows | ✅ Nothing bypasses authorization |
| Audit Logging with IP Tracking | ✅ All critical actions logged |
| Upload Size Limit (5MB) | ✅ Configured |
| Session-Based Authentication | ✅ Working |
| Rate Limiting on Login | 🚧 Not yet implemented |
| Session Timeout | 🚧 Not yet implemented |
| Global Error Handlers (404/500) | 🚧 Not yet implemented |

---

## 📝 License

This project is developed for educational purposes.

---

> **Note:** This project is under active development. Features marked with 🚧 are scaffolded and planned for future implementation. The core system (authentication, approval workflows, data upload, cross-section access, notifications) is fully functional.