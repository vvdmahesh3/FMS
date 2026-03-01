---
description: FMS Complete System Architecture & Backend Implementation Plan
---

# FMS — System Architecture & Implementation Plan

## 🔑 Three-Level Hierarchy

| Level | Role    | Color  | Auth Method          | Dashboard Access |
|-------|---------|--------|----------------------|------------------|
| L01   | Student | Blue   | PIN + Password       | Read-only portal |
| L02   | Faculty | Green  | Faculty ID + Password| Section manager  |
| L03   | HOD     | Red    | Access Code          | Full oversight   |

---

## 📊 Permission Matrix

### HOD (Level 03) — God Mode for their Department
| Permission              | Scope                             |
|-------------------------|-----------------------------------|
| approve_faculty         | Approve/reject faculty registrations |
| assign_section          | Assign section to approved faculty |
| view_all_faculty        | View all faculty in department     |
| view_all_students       | View all students across sections  |
| view_cross_section_reqs | Monitor cross-section data requests|
| view_audit_logs         | Full audit trail                   |
| manage_department       | Edit department configuration      |
| send_notifications      | Send announcements                 |

### Faculty (Level 02) — Section Owner
| Permission              | Scope                             |
|-------------------------|-----------------------------------|
| upload_students         | Upload student data for own section|
| view_own_students       | View students in assigned section  |
| edit_own_students       | Edit student records (own section) |
| approve_manual_students | Approve/reject manual registrations|
| request_cross_section   | Request access to other sections   |
| respond_cross_section   | Accept/reject incoming requests    |
| view_notifications      | View own notifications             |
| manage_profile          | Edit own profile                   |

### Student (Level 01) — Read-Only Consumer
| Permission              | Scope                             |
|-------------------------|-----------------------------------|
| view_profile            | View own profile only              |
| complete_profile        | Fill missing profile data          |
| view_notifications      | View own notifications             |
| ❌ edit_data            | CANNOT edit their own data         |
| ❌ view_others          | CANNOT see other students' data    |

---

## 🔄 Complete System Flow

### Phase 1: HOD Initialization
1. HOD visits `/hod` → selects "Initialize Department"
2. Fills: name, department, batch, sections count
3. System generates Access Code → HOD saves it
4. HOD logs in with Access Code → enters HOD Dashboard

### Phase 2: Faculty Registration & Approval
1. Faculty visits `/faculty` → selects "Create Account"
2. Fills: name, dept, section, HOD name, students count, year, password
3. System creates Faculty record with `approved=False`
4. System generates Faculty ID (shown in modal)
5. **HOD gets notification**: "New faculty registration pending"
6. HOD reviews in dashboard → Approves/Rejects
7. On approve: HOD confirms section assignment
8. **Faculty gets notification**: "Approved! Section X assigned. Your ID: FAC-xxx"

### Phase 3: Student Data Upload
1. Approved faculty logs in → redirected to Faculty Dashboard
2. System shows prompt: "Upload your section's student data"
3. Faculty uploads CSV/XLSX with student PIN + Name (min)
4. System parses file → auto-creates student profiles
5. Students get temp passwords and `must_change_password=True`
6. **Students get notification**: "Profile created. Complete your profile"
7. If faculty doesn't upload: system shows reminder

### Phase 4: Student Access
1. Students whose profiles were created by faculty → login with PIN + temp password
2. Students not in upload → register manually via student_register
3. Manual registrations go to `is_pending=True` → faculty approves
4. **Faculty gets notification**: "New manual registration from [name]"

### Phase 5: Cross-Section Access
1. Teacher A wants Section B data → sends request
2. **Teacher B gets notification**: "Section A teacher requests access"
3. Teacher B approves/rejects
4. **HOD gets notification**: "Cross-section request: A→B [approved/rejected]"
5. If approved: Teacher A can view (read-only) Section B students

---

## 🗄️ Database Schema Changes

### New Models Required:
1. **Notification** — Central notification system
2. **CrossSectionRequest** — Cross-section data access requests
3. **StudentUploadLog** — Track file uploads

### Model Updates:
- **Faculty**: Add `year` column, `section_assigned_at`
- **HOD**: Add `hod_id` field (unique system ID like faculty_id)
- **Student**: Already well-structured ✅

---

## 📁 File Structure (What to Build)

```
app/
├── models/
│   ├── notification.py      ← NEW
│   ├── cross_section_req.py ← NEW  
│   └── (existing models updated)
├── routes/
│   ├── hod_routes.py        ← NEW (HOD dashboard, approvals, notifications)
│   ├── faculty_dashboard.py ← NEW (Faculty dashboard, features routing)
│   ├── student_routes.py    ← NEW (Student dashboard, profile)
│   ├── notification_routes.py ← NEW (API for notifications)
│   └── (existing routes updated)
├── utils/
│   ├── notification_service.py ← NEW
│   └── (existing utils kept)
└── templates/
    ├── dashboard/
    │   ├── hod_dashboard.html      ← REDESIGN
    │   ├── faculty_dashboard.html  ← REDESIGN  
    │   └── student_dashboard.html  ← REDESIGN
    └── (existing auth templates kept)
```

---

## 🚨 Safety Rules
- NEVER break existing auth flow (login/register/gateway pages)
- NEVER delete existing database data
- Use `db.create_all()` which only ADDS new tables/columns
- All new features behind proper session checks
- All actions logged to AuditLog
