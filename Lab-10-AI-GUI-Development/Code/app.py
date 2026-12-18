"""UITU Student Portal FastAPI backend for CSE-301 Lab 10.

Reuses temu-clone's offline-resilient FastAPI + static asset architecture
with zero external CDN dependencies.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import hmac
import os
from pathlib import Path
from typing import Final, Literal

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

PORT: Final[int] = int(os.environ.get("PORT", "8010"))
STATIC_DIR: Final[Path] = Path(__file__).resolve().parent / "static"

GRADE_POINTS: Final[dict[str, float]] = {
    "A": 4.00,
    "A-": 3.70,
    "B+": 3.30,
    "B": 3.00,
    "B-": 2.70,
    "C+": 2.30,
    "C": 2.00,
    "C-": 1.70,
    "D+": 1.30,
    "D": 1.00,
    "F": 0.00,
}

ATTENDANCE_THRESHOLD: Final[float] = 75.0
PRIOR_CREDITS: Final[int] = 68
PRIOR_CGPA: Final[float] = 3.54
PRIOR_SGPA: Final[float] = 3.62
_DEMO_PASS_SHA256: Final[str] = (
    "59e883cafa0d2b4e0fe1f7a54a3d58f882b2921a2fb29df0815406823dbe77ef"
)

LabStatus = Literal["Completed", "In Progress", "Pending"]


class LoginRequest(BaseModel):
    """Credentials payload for UITU student portal authentication."""

    student_id: str = Field(..., min_length=3, max_length=32)
    password: str = Field(..., min_length=4, max_length=64)


class SimulateGpaRequest(BaseModel):
    """Course-to-grade mapping for What-If SGPA/CGPA simulation."""

    grades: dict[str, str] = Field(..., min_length=1)


class LabUpdateRequest(BaseModel):
    """Payload to update a CSE-301 lab submission status."""

    status: LabStatus
    notes: str | None = Field(default=None, max_length=200)


class CourseItem(BaseModel):
    """Enrolled course record including attendance warning state."""

    code: str
    title: str
    credits: int
    instructor: str
    classes_held: int
    classes_attended: int
    attendance_pct: float
    low_attendance: bool
    current_grade: str
    schedule_slot: str


class LabRecord(BaseModel):
    """CSE-301 Lab 1-11 submission tracker entry."""

    lab_id: int
    title: str
    topic: str
    status: LabStatus
    deliverables: str
    notes: str
    updated_at: str


def _default_student_profile() -> dict[str, object]:
    """Return canonical UITU student profile for Muzammil Ahmed."""
    return {
        "student_id": "24sp-038-se",
        "name": "Muzammil Ahmed",
        "program": "BS Software Engineering",
        "semester": "Fall 2026 (5th Semester)",
        "section": "SE-24-A",
        "advisor": "Dr. Kamran Siddiqui",
        "email": "24sp-038-se@uitu.edu.pk",
        "campus": "UIT University Main Campus, Gulshan-e-Iqbal",
        "cgpa": PRIOR_CGPA,
        "prior_sgpa": PRIOR_SGPA,
        "earned_credits": PRIOR_CREDITS,
        "registered_credits": 17,
        "fee_status": "Paid (Verified)",
    }


def _default_courses() -> list[CourseItem]:
    """Build Fall 2026 enrolled courses with computed attendance flags."""
    raw_courses: list[dict[str, object]] = [
        {
            "code": "CSE-301",
            "title": "Software Construction and Development",
            "credits": 4,
            "instructor": "Dr. Ayesha Tariq",
            "classes_held": 25,
            "classes_attended": 23,
            "current_grade": "A",
            "schedule_slot": "Mon/Wed 09:00-10:30, Fri Lab 14:00",
        },
        {
            "code": "CSE-305",
            "title": "Operating Systems",
            "credits": 4,
            "instructor": "Prof. Salman Raza",
            "classes_held": 25,
            "classes_attended": 21,
            "current_grade": "B+",
            "schedule_slot": "Tue/Thu 10:30-12:00, Thu Lab 14:00",
        },
        {
            "code": "SWE-302",
            "title": "Software Design and Architecture",
            "credits": 3,
            "instructor": "Engr. Hina Fatima",
            "classes_held": 21,
            "classes_attended": 15,
            "current_grade": "B",
            "schedule_slot": "Mon/Wed 11:00-12:30",
        },
        {
            "code": "CSC-311",
            "title": "Computer Networks",
            "credits": 3,
            "instructor": "Dr. Bilal Ahmed",
            "classes_held": 24,
            "classes_attended": 21,
            "current_grade": "A-",
            "schedule_slot": "Tue/Thu 09:00-10:30",
        },
        {
            "code": "MGT-204",
            "title": "Technical and Business Writing",
            "credits": 3,
            "instructor": "Ms. Sana Javed",
            "classes_held": 18,
            "classes_attended": 14,
            "current_grade": "B+",
            "schedule_slot": "Fri 09:30-12:30",
        },
    ]
    items: list[CourseItem] = []
    for entry in raw_courses:
        held = int(str(entry["classes_held"]))
        attended = int(str(entry["classes_attended"]))
        pct = round((attended / held) * 100.0, 1)
        items.append(
            CourseItem(
                code=str(entry["code"]),
                title=str(entry["title"]),
                credits=int(str(entry["credits"])),
                instructor=str(entry["instructor"]),
                classes_held=held,
                classes_attended=attended,
                attendance_pct=pct,
                low_attendance=pct < ATTENDANCE_THRESHOLD,
                current_grade=str(entry["current_grade"]),
                schedule_slot=str(entry["schedule_slot"]),
            )
        )
    return items


def _default_notices() -> list[dict[str, str]]:
    """Return campus and departmental academic notices."""
    return [
        {
            "id": "NTC-2026-14",
            "date": "2026-12-18",
            "category": "Academics",
            "title": "CSE-301 Labs 7-11 Final Submission Window",
            "detail": (
                "Upload completed Lab 7-11 Python artifacts and .docx "
                "reports before December 24, 2026."
            ),
        },
        {
            "id": "NTC-2026-11",
            "date": "2026-12-14",
            "category": "Attendance",
            "title": "Minimum 75% Attendance Advisory",
            "detail": (
                "Students below 75% in any registered course must meet "
                "their faculty advisor prior to final examinations."
            ),
        },
        {
            "id": "NTC-2026-09",
            "date": "2026-12-10",
            "category": "Examinations",
            "title": "Fall 2026 Final Term Admit Cards",
            "detail": (
                "Admit cards are unlocked automatically for students with "
                "cleared Fall 2026 tuition challans."
            ),
        },
    ]


def _default_timetable() -> list[dict[str, str]]:
    """Return weekly Fall 2026 timetable slots."""
    return [
        {
            "day": "Monday",
            "time": "09:00 - 10:30",
            "code": "CSE-301",
            "title": "Software Construction and Development",
            "room": "AB-204",
            "instructor": "Dr. Ayesha Tariq",
        },
        {
            "day": "Monday",
            "time": "11:00 - 12:30",
            "code": "SWE-302",
            "title": "Software Design and Architecture",
            "room": "AB-108",
            "instructor": "Engr. Hina Fatima",
        },
        {
            "day": "Tuesday",
            "time": "09:00 - 10:30",
            "code": "CSC-311",
            "title": "Computer Networks",
            "room": "AB-302",
            "instructor": "Dr. Bilal Ahmed",
        },
        {
            "day": "Tuesday",
            "time": "10:30 - 12:00",
            "code": "CSE-305",
            "title": "Operating Systems",
            "room": "AB-201",
            "instructor": "Prof. Salman Raza",
        },
        {
            "day": "Wednesday",
            "time": "09:00 - 10:30",
            "code": "CSE-301",
            "title": "Software Construction and Development",
            "room": "AB-204",
            "instructor": "Dr. Ayesha Tariq",
        },
        {
            "day": "Wednesday",
            "time": "11:00 - 12:30",
            "code": "SWE-302",
            "title": "Software Design and Architecture",
            "room": "AB-108",
            "instructor": "Engr. Hina Fatima",
        },
        {
            "day": "Thursday",
            "time": "10:30 - 12:00",
            "code": "CSE-305",
            "title": "Operating Systems",
            "room": "AB-201",
            "instructor": "Prof. Salman Raza",
        },
        {
            "day": "Thursday",
            "time": "14:00 - 16:30",
            "code": "CSE-305L",
            "title": "Operating Systems Lab",
            "room": "CS-Lab-03",
            "instructor": "Prof. Salman Raza",
        },
        {
            "day": "Friday",
            "time": "09:30 - 12:30",
            "code": "MGT-204",
            "title": "Technical and Business Writing",
            "room": "LH-02",
            "instructor": "Ms. Sana Javed",
        },
        {
            "day": "Friday",
            "time": "14:00 - 16:30",
            "code": "CSE-301L",
            "title": "Software Construction Lab",
            "room": "SE-Lab-02",
            "instructor": "Dr. Ayesha Tariq",
        },
    ]


def _default_fees() -> dict[str, object]:
    """Return current semester fee challan and historical ledger."""
    return {
        "current_challan": {
            "challan_no": "UITU-2026-84102",
            "semester": "Fall 2026",
            "due_date": "2026-09-15",
            "paid_date": "2026-09-10",
            "status": "Paid",
            "total_pkr": 148500,
            "breakdown": [
                {
                    "item": "Tuition Fee (17 Credit Hours)",
                    "amount_pkr": 127500,
                },
                {
                    "item": "Software Engineering Lab & Cloud Fee",
                    "amount_pkr": 12000,
                },
                {
                    "item": "Examination & Library Fund",
                    "amount_pkr": 9000,
                },
            ],
        },
        "ledger": [
            {
                "semester": "Fall 2026",
                "challan_no": "UITU-2026-84102",
                "amount_pkr": 148500,
                "status": "Paid",
                "paid_date": "2026-09-10",
            },
            {
                "semester": "Spring 2026",
                "challan_no": "UITU-2026-41980",
                "amount_pkr": 142000,
                "status": "Paid",
                "paid_date": "2026-02-05",
            },
            {
                "semester": "Fall 2025",
                "challan_no": "UITU-2025-77412",
                "amount_pkr": 139000,
                "status": "Paid",
                "paid_date": "2025-09-08",
            },
            {
                "semester": "Spring 2025",
                "challan_no": "UITU-2025-33219",
                "amount_pkr": 136000,
                "status": "Paid",
                "paid_date": "2025-02-09",
            },
        ],
    }


def _default_transcript() -> dict[str, object]:
    """Return academic transcript spanning completed and active terms."""
    return {
        "student_id": "24sp-038-se",
        "student_name": "Muzammil Ahmed",
        "program": "BS Software Engineering",
        "cumulative_cgpa": PRIOR_CGPA,
        "earned_credits": PRIOR_CREDITS,
        "grade_scale": GRADE_POINTS,
        "semesters": [
            {
                "term": "Spring 2024",
                "sgpa": 3.41,
                "credits": 16,
                "status": "Completed",
                "courses": [
                    {
                        "code": "CSC-101",
                        "title": "Programming Fundamentals",
                        "credits": 4,
                        "grade": "A-",
                        "points": 3.70,
                    },
                    {
                        "code": "CSC-103",
                        "title": "Applied Physics",
                        "credits": 3,
                        "grade": "B+",
                        "points": 3.30,
                    },
                    {
                        "code": "MTH-101",
                        "title": "Calculus & Analytical Geometry",
                        "credits": 3,
                        "grade": "B",
                        "points": 3.00,
                    },
                    {
                        "code": "ENG-101",
                        "title": "Functional English",
                        "credits": 3,
                        "grade": "A-",
                        "points": 3.70,
                    },
                    {
                        "code": "HUM-101",
                        "title": "Islamic Studies & Ethics",
                        "credits": 3,
                        "grade": "B+",
                        "points": 3.30,
                    },
                ],
            },
            {
                "term": "Fall 2024",
                "sgpa": 3.52,
                "credits": 17,
                "status": "Completed",
                "courses": [
                    {
                        "code": "CSC-102",
                        "title": "Object Oriented Programming",
                        "credits": 4,
                        "grade": "A",
                        "points": 4.00,
                    },
                    {
                        "code": "CSC-110",
                        "title": "Discrete Structures",
                        "credits": 3,
                        "grade": "B+",
                        "points": 3.30,
                    },
                    {
                        "code": "MTH-104",
                        "title": "Linear Algebra",
                        "credits": 3,
                        "grade": "B",
                        "points": 3.00,
                    },
                    {
                        "code": "ENG-102",
                        "title": "Communication Skills",
                        "credits": 3,
                        "grade": "A-",
                        "points": 3.70,
                    },
                    {
                        "code": "SWE-101",
                        "title": "Intro to Software Engineering",
                        "credits": 4,
                        "grade": "B+",
                        "points": 3.30,
                    },
                ],
            },
            {
                "term": "Spring 2025",
                "sgpa": 3.60,
                "credits": 17,
                "status": "Completed",
                "courses": [
                    {
                        "code": "CSC-201",
                        "title": "Data Structures and Algorithms",
                        "credits": 4,
                        "grade": "A",
                        "points": 4.00,
                    },
                    {
                        "code": "CSC-211",
                        "title": "Database Management Systems",
                        "credits": 4,
                        "grade": "A-",
                        "points": 3.70,
                    },
                    {
                        "code": "SWE-202",
                        "title": "Software Requirement Engineering",
                        "credits": 3,
                        "grade": "B+",
                        "points": 3.30,
                    },
                    {
                        "code": "MTH-202",
                        "title": "Probability and Statistics",
                        "credits": 3,
                        "grade": "B",
                        "points": 3.00,
                    },
                    {
                        "code": "HUM-201",
                        "title": "Pakistan Studies",
                        "credits": 3,
                        "grade": "A-",
                        "points": 3.70,
                    },
                ],
            },
            {
                "term": "Spring 2026",
                "sgpa": PRIOR_SGPA,
                "credits": 18,
                "status": "Completed",
                "courses": [
                    {
                        "code": "CSC-220",
                        "title": "Computer Organization & Assembly",
                        "credits": 4,
                        "grade": "A-",
                        "points": 3.70,
                    },
                    {
                        "code": "SWE-210",
                        "title": "Human Computer Interaction",
                        "credits": 3,
                        "grade": "A",
                        "points": 4.00,
                    },
                    {
                        "code": "CSC-230",
                        "title": "Theory of Automata",
                        "credits": 3,
                        "grade": "B+",
                        "points": 3.30,
                    },
                    {
                        "code": "SWE-215",
                        "title": "Software Quality Assurance",
                        "credits": 4,
                        "grade": "A-",
                        "points": 3.70,
                    },
                    {
                        "code": "MGT-101",
                        "title": "Principles of Management",
                        "credits": 4,
                        "grade": "B+",
                        "points": 3.30,
                    },
                ],
            },
        ],
    }


def _default_labs() -> list[LabRecord]:
    """Return CSE-301 Labs 1-11 submission tracker records."""
    lab_specs: list[tuple[int, str, str, LabStatus, str]] = [
        (
            1,
            "Lab 1: Requirements Gathering",
            "Stakeholders, User & System Requirements",
            "Completed",
            "Lab1.pdf",
        ),
        (
            2,
            "Lab 2: Project Planning & Risk Tracking",
            "Team Charter, Gantt & Risk Register",
            "Completed",
            "Lab2 artifacts",
        ),
        (
            3,
            "Lab 3: System Modeling & OOP",
            "UML Class Diagrams & Python OOP",
            "Completed",
            "Lab3_Muzi.docx + Python scripts",
        ),
        (
            4,
            "Lab 4: Functional Programming",
            "Pure Functions, Map/Filter/Reduce",
            "Completed",
            "Lab4.docx + lab 4/*.py",
        ),
        (
            5,
            "Lab 5: Static Analysis & Refactoring",
            "Flake8, Pylint, Mypy & Bandit Audits",
            "Completed",
            "Lab5.docx + lab 5/*.py",
        ),
        (
            6,
            "Lab 6: Fault Tolerance & Exceptions",
            "Retry & Atomic Checkpoint Recovery",
            "Completed",
            "Lab6.docx + lab 6/*.py",
        ),
        (
            7,
            "Lab 7: Concurrent Programming",
            "Threads, Processes & IPC Counter",
            "Completed",
            "Lab7.docx + lab 7/*.py",
        ),
        (
            8,
            "Lab 8: Abstract Data Types",
            "Matrix, Sparse Matrix & Undo/Redo",
            "Completed",
            "Lab8.docx + lab 8/*.py",
        ),
        (
            9,
            "Lab 9: Test-Driven Development",
            "Unit Testing & ShoppingCart TDD",
            "Completed",
            "Lab9.docx + lab 9/*.py",
        ),
        (
            10,
            "Lab 10: GUI Development using AI",
            "UITU Student Portal + Added Features",
            "In Progress",
            "Lab10.docx + lab 10/",
        ),
        (
            11,
            "Lab 11: Git & GitHub Workflow",
            "SCD-Labs Repo, Branches & PR Flow",
            "Pending",
            "Lab11.docx + lab 11/SCD-Labs/",
        ),
    ]
    now = "2026-12-18T17:30:00Z"
    return [
        LabRecord(
            lab_id=lab_id,
            title=title,
            topic=topic,
            status=lab_status,
            deliverables=deliverables,
            notes="",
            updated_at=now,
        )
        for lab_id, title, topic, lab_status, deliverables in lab_specs
    ]


def _determine_standing(cgpa: float) -> str:
    """Return UITU academic standing label for a projected CGPA."""
    if cgpa >= 3.75:
        return "Chancellor's Honor Roll"
    if cgpa >= 3.50:
        return "Dean's Honor List"
    if cgpa >= 2.00:
        return "Good Academic Standing"
    return "Academic Probation Warning"


def create_app() -> FastAPI:
    """Create and configure the standalone UITU Student Portal FastAPI app."""
    portal_app = FastAPI(
        title="UITU Student Portal (CSE-301 Lab 10)",
        version="1.0.0",
    )

    courses = _default_courses()
    course_map = {course.code: course for course in courses}
    labs = _default_labs()
    lab_map = {lab.lab_id: lab for lab in labs}

    if STATIC_DIR.is_dir():
        portal_app.mount(
            "/static",
            StaticFiles(directory=str(STATIC_DIR)),
            name="static-assets",
        )

    @portal_app.get("/", response_model=None)
    def serve_index() -> FileResponse | JSONResponse:
        """Serve the offline-resilient single-page UITU Student Portal."""
        index_path = STATIC_DIR / "index.html"
        if index_path.is_file():
            return FileResponse(str(index_path))
        return JSONResponse(
            status_code=200,
            content={"status": "ok", "service": "UITU Student Portal"},
        )

    @portal_app.get("/api/health")
    def health_check() -> dict[str, str]:
        """Health endpoint verifying backend readiness."""
        return {
            "status": "ok",
            "service": "UITU Student Portal",
            "version": "1.0.0",
        }

    @portal_app.post("/api/auth/login")
    def login(payload: LoginRequest) -> dict[str, object]:
        """Authenticate demo student account 24sp-038-se."""
        normalized_id = payload.student_id.strip().lower()
        submitted_digest = hashlib.sha256(
            payload.password.encode("utf-8")
        ).hexdigest()
        valid_pass = hmac.compare_digest(submitted_digest, _DEMO_PASS_SHA256)
        if normalized_id != "24sp-038-se" or not valid_pass:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=(
                    "Invalid Student ID or password. Use demo credentials "
                    "24sp-038-se / uitu2026."
                ),
            )
        return {
            "authenticated": True,
            "token": "uitu-demo-session-24sp-038-se",
            "student": _default_student_profile(),
        }

    @portal_app.get("/api/portal/overview")
    def get_overview() -> dict[str, object]:
        """Return academic summary, attendance alerts, and notices."""
        low_count = sum(1 for item in courses if item.low_attendance)
        completed_labs = sum(
            1 for lab in labs if lab.status == "Completed"
        )
        return {
            "student": _default_student_profile(),
            "kpis": {
                "cgpa": PRIOR_CGPA,
                "prior_sgpa": PRIOR_SGPA,
                "earned_credits": PRIOR_CREDITS,
                "registered_credits": sum(c.credits for c in courses),
                "fee_status": "Paid (Challan #UITU-2026-84102)",
                "low_attendance_count": low_count,
                "completed_labs": completed_labs,
                "total_labs": len(labs),
            },
            "notices": _default_notices(),
        }

    @portal_app.get("/api/portal/courses")
    def get_courses() -> dict[str, object]:
        """Return enrolled Fall 2026 courses with <75% attendance flags."""
        return {
            "semester": "Fall 2026",
            "attendance_threshold": ATTENDANCE_THRESHOLD,
            "courses": [course.model_dump() for course in courses],
        }

    @portal_app.get("/api/portal/timetable")
    def get_timetable() -> dict[str, object]:
        """Return weekly class & lab timetable."""
        return {
            "semester": "Fall 2026",
            "slots": _default_timetable(),
        }

    @portal_app.get("/api/portal/fees")
    def get_fees() -> dict[str, object]:
        """Return Fall 2026 fee challan and semester fee ledger."""
        return deepcopy(_default_fees())

    @portal_app.get("/api/portal/transcript")
    def get_transcript() -> dict[str, object]:
        """Return historical semester grades and current enrollment."""
        transcript = deepcopy(_default_transcript())
        transcript["current_courses"] = [
            course.model_dump() for course in courses
        ]
        return transcript

    @portal_app.post("/api/portal/simulate-gpa")
    def simulate_gpa(payload: SimulateGpaRequest) -> dict[str, object]:
        """Compute projected SGPA & CGPA from What-If course letter grades."""
        total_credits = 0
        total_quality_points = 0.0
        breakdown: list[dict[str, object]] = []

        for code, course in course_map.items():
            chosen_grade = payload.grades.get(code, course.current_grade)
            clean_grade = chosen_grade.strip().upper()
            if clean_grade not in GRADE_POINTS:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Unsupported grade '{chosen_grade}' for {code}.",
                )
            pts = GRADE_POINTS[clean_grade]
            quality_pts = round(pts * course.credits, 2)
            total_credits += course.credits
            total_quality_points += pts * course.credits
            breakdown.append(
                {
                    "code": code,
                    "title": course.title,
                    "credits": course.credits,
                    "grade": clean_grade,
                    "grade_points": pts,
                    "quality_points": quality_pts,
                }
            )

        unknown_codes = [
            code for code in payload.grades if code not in course_map
        ]
        if unknown_codes:
            joined = ", ".join(sorted(unknown_codes))
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown course code(s): {joined}.",
            )

        projected_sgpa = round(total_quality_points / total_credits, 2)
        prior_points = PRIOR_CGPA * PRIOR_CREDITS
        projected_cgpa = round(
            (prior_points + total_quality_points)
            / (PRIOR_CREDITS + total_credits),
            2,
        )
        delta_cgpa = round(projected_cgpa - PRIOR_CGPA, 2)
        return {
            "projected_sgpa": projected_sgpa,
            "projected_cgpa": projected_cgpa,
            "prior_cgpa": PRIOR_CGPA,
            "delta_cgpa": delta_cgpa,
            "total_semester_credits": total_credits,
            "total_cumulative_credits": PRIOR_CREDITS + total_credits,
            "projected_standing": _determine_standing(projected_cgpa),
            "breakdown": breakdown,
        }

    @portal_app.get("/api/portal/labs")
    def get_labs() -> dict[str, object]:
        """Return CSE-301 Lab 1-11 submission tracker records."""
        completed = sum(1 for item in labs if item.status == "Completed")
        return {
            "course_code": "CSE-301",
            "completed_count": completed,
            "total_count": len(labs),
            "labs": [lab.model_dump() for lab in labs],
        }

    @portal_app.patch("/api/portal/labs/{lab_id}")
    def update_lab(
        lab_id: int,
        payload: LabUpdateRequest,
    ) -> dict[str, object]:
        """Update status and optional notes for a CSE-301 lab."""
        lab = lab_map.get(lab_id)
        if lab is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Lab {lab_id} not found (valid range: 1-11).",
            )
        lab.status = payload.status
        if payload.notes is not None:
            lab.notes = payload.notes.strip()
        lab.updated_at = datetime.now(timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        completed = sum(1 for item in labs if item.status == "Completed")
        return {
            "lab": lab.model_dump(),
            "completed_count": completed,
            "total_count": len(labs),
        }

    return portal_app


app = create_app()


def main() -> None:
    """Run the UITU Student Portal via Uvicorn."""
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")


if __name__ == "__main__":
    main()
