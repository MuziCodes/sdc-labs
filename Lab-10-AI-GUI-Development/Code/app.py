"""UITU Student Portal (eDU SMARTZ Replica) FastAPI backend for Lab 10.

Faithfully models the real UIT University eDU SMARTZ Student Portal while
adding student-focused productivity features and keeping zero external CDN
dependencies.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import hmac
import math
import os
from pathlib import Path
import sys
from typing import Final, Literal, cast

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import uvicorn

_LAB10_DIR: Final[Path] = Path(__file__).resolve().parent
if str(_LAB10_DIR) not in sys.path:
    sys.path.insert(0, str(_LAB10_DIR))

# pylint: disable=wrong-import-position
import portal_data as pdata  # noqa: E402

PORT: Final[int] = int(os.environ.get("PORT", "8010"))
STATIC_DIR: Final[Path] = _LAB10_DIR / "static"
_DEMO_PASS_SHA256: Final[str] = (
    "59e883cafa0d2b4e0fe1f7a54a3d58f882b2921a2fb29df0815406823dbe77ef"
)

LabStatus = Literal["Completed", "In Progress", "Pending"]
TodoStatus = Literal["Pending", "In Progress", "Completed"]
TodoPriority = Literal["High", "Medium", "Low"]


class LoginRequest(BaseModel):
    """Credentials payload for UITU eDU SMARTZ student authentication."""

    student_id: str = Field(..., min_length=3, max_length=32)
    password: str = Field(..., min_length=4, max_length=64)


class SimulateGpaRequest(BaseModel):
    """Course-to-grade mapping for What-If SGPA/CGPA simulation."""

    grades: dict[str, str] = Field(..., min_length=1)


class LabUpdateRequest(BaseModel):
    """Payload to update a CSE-301 lab submission status."""

    status: LabStatus
    notes: str | None = Field(default=None, max_length=200)


class TodoCreateRequest(BaseModel):
    """Payload to create a task in the eDU SMARTZ Todo List."""

    task: str = Field(..., min_length=2, max_length=140)
    due_date: str = Field(..., min_length=6, max_length=20)
    active: bool = True
    status: TodoStatus = "Pending"
    priority: TodoPriority = "Medium"


class CourseItem(BaseModel):
    """Enrolled Fall 2026 course with attendance and 75% margin metrics."""

    code: str
    section_code: str
    title: str
    credits: int
    instructor: str
    room: str
    scheduled_classes: int
    classes_held: int
    classes_attended: int
    attendance_pct: float
    low_attendance: bool
    safe_skips: int
    classes_needed_for_75: int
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


class TodoRecord(BaseModel):
    """Student Todo List record matching eDU SMARTZ columns."""

    todo_id: int
    task: str
    due_date: str
    created_date: str
    active: bool
    status: TodoStatus
    priority: TodoPriority


@dataclass
class PortalState:
    """In-memory session state for one portal FastAPI instance."""

    student: dict[str, object]
    courses: list[CourseItem]
    course_map: dict[str, CourseItem]
    labs: list[LabRecord]
    lab_map: dict[int, LabRecord]
    todos: list[TodoRecord]
    elms_topics: dict[str, list[dict[str, object]]]
    activity_log: list[dict[str, str]]


def compute_attendance_margin(
    conducted: int,
    attended: int,
    threshold: float = pdata.ATTENDANCE_THRESHOLD,
) -> tuple[int, int]:
    """Compute (safe_skips, classes_needed) against the 75% requirement."""
    if conducted <= 0:
        return (0, 0)
    ratio = threshold / 100.0
    current_pct = (attended / conducted) * 100.0
    if current_pct >= threshold:
        max_total = math.floor(attended / ratio)
        return (max(0, max_total - conducted), 0)
    needed = math.ceil((ratio * conducted - attended) / (1.0 - ratio))
    return (0, max(1, needed))


def _build_courses() -> list[CourseItem]:
    """Build typed Fall 2026 CourseItem records with attendance margins."""
    items: list[CourseItem] = []
    for entry in pdata.default_raw_courses():
        held = int(str(entry["classes_held"]))
        attended = int(str(entry["classes_attended"]))
        pct = round((attended / held) * 100.0, 1)
        safe_skips, needed = compute_attendance_margin(held, attended)
        items.append(
            CourseItem(
                code=str(entry["code"]),
                section_code=str(entry["section_code"]),
                title=str(entry["title"]),
                credits=int(str(entry["credits"])),
                instructor=str(entry["instructor"]),
                room=str(entry["room"]),
                scheduled_classes=int(str(entry["scheduled_classes"])),
                classes_held=held,
                classes_attended=attended,
                attendance_pct=pct,
                low_attendance=pct < pdata.ATTENDANCE_THRESHOLD,
                safe_skips=safe_skips,
                classes_needed_for_75=needed,
                current_grade=str(entry["current_grade"]),
                schedule_slot=str(entry["schedule_slot"]),
            )
        )
    return items


def _build_labs() -> list[LabRecord]:
    """Construct typed CSE-301 Lab 1-11 records."""
    timestamp = "2026-12-18T16:30:00Z"
    return [
        LabRecord(
            lab_id=lab_id,
            title=title,
            topic=topic,
            status=cast(LabStatus, lab_status),
            deliverables=deliverables,
            notes="",
            updated_at=timestamp,
        )
        for lab_id, title, topic, lab_status, deliverables in (
            pdata.default_lab_specs()
        )
    ]


def _build_todos() -> list[TodoRecord]:
    """Construct starter student Todo List items for eDU SMARTZ."""
    return [
        TodoRecord(
            todo_id=1,
            task="Finalize CSE-301 Lab 10 eDU SMARTZ portal screenshots",
            due_date="20-Dec-2026",
            created_date="18-Dec-2026",
            active=True,
            status="In Progress",
            priority="High",
        ),
        TodoRecord(
            todo_id=2,
            task="Attend next 5 CSC-302 classes to clear 75% threshold",
            due_date="26-Dec-2026",
            created_date="15-Dec-2026",
            active=True,
            status="Pending",
            priority="High",
        ),
        TodoRecord(
            todo_id=3,
            task="Push SCD-Labs repository to GitHub for Lab 11",
            due_date="22-Dec-2026",
            created_date="18-Dec-2026",
            active=True,
            status="Pending",
            priority="Medium",
        ),
    ]


def _determine_standing(cgpa: float) -> str:
    """Map projected CGPA to UITU academic standing label."""
    if cgpa >= 3.50:
        return "Dean's Honor List"
    if cgpa >= 3.00:
        return "Good Academic Standing"
    if cgpa >= 2.00:
        return "Satisfactory Standing"
    return "Academic Probation Warning"


def _verify_credentials(student_id: str, password: str) -> bool:
    """Validate demo UITU student portal credentials safely."""
    normalized_id = student_id.strip().lower()
    digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
    valid_id = hmac.compare_digest(normalized_id, "24sp-038-se")
    valid_pw = hmac.compare_digest(digest, _DEMO_PASS_SHA256)
    return valid_id and valid_pw


def _register_core_routes(portal_app: FastAPI, state: PortalState) -> None:
    """Register auth, dashboard, courses, ELMS, exams, and fee routes."""

    @portal_app.get("/", response_model=None)
    def serve_index() -> FileResponse:
        """Serve the offline-resilient single-page UITU eDU SMARTZ portal."""
        return FileResponse(STATIC_DIR / "index.html")

    @portal_app.get("/api/health")
    def health() -> dict[str, str]:
        """Return service readiness probe for tests and startup checks."""
        return {
            "status": "ok",
            "service": "UITU Student Portal",
            "theme": "eDU SMARTZ",
            "version": "2.0.0",
        }

    @portal_app.post("/api/auth/login", response_model=None)
    def login(payload: LoginRequest) -> JSONResponse:
        """Authenticate the demo UITU student account."""
        if not _verify_credentials(payload.student_id, payload.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=(
                    "Invalid Student ID or password. Demo credentials: "
                    "24SP-038-SE / uitu2026"
                ),
            )
        return JSONResponse(
            {
                "authenticated": True,
                "student": deepcopy(state.student),
                "message": "Signed in to UIT University eDU SMARTZ Portal.",
            }
        )

    @portal_app.get("/api/portal/overview")
    def get_overview() -> dict[str, object]:
        """Return Dashboard My Stats, Overview, Activity, Notices & GPA."""
        low_att = [c for c in state.courses if c.low_attendance]
        avg_att = round(
            sum(c.attendance_pct for c in state.courses) / len(state.courses),
            2,
        )
        completed_labs = sum(
            1 for item in state.labs if item.status == "Completed"
        )
        transcript = pdata.default_transcript()
        fees = pdata.default_fees()
        semesters_raw = transcript["semesters"]
        gpa_history: list[dict[str, object]] = []
        if isinstance(semesters_raw, list):
            for sem in semesters_raw:
                gpa_history.append(
                    {
                        "term": sem["term"],
                        "sgpa": sem["sgpa"],
                        "cgpa": sem["cgpa"],
                    }
                )
        return {
            "student": deepcopy(state.student),
            "kpis": {
                "current_balance": 0.0,
                "cgpa": pdata.PRIOR_CGPA,
                "prior_sgpa": pdata.PRIOR_SGPA,
                "registered_courses": len(state.courses),
                "average_attendance": avg_att,
                "earned_credits": pdata.PRIOR_CREDITS,
                "total_degree_credits": pdata.DEGREE_TOTAL_CREDITS,
                "degree_completion_pct": state.student[
                    "degree_completion_pct"
                ],
                "registered_credits": sum(c.credits for c in state.courses),
                "low_attendance_count": len(low_att),
                "fee_status": "Paid",
                "labs_completed": completed_labs,
                "labs_total": len(state.labs),
            },
            "courses": [c.model_dump() for c in state.courses],
            "activity": deepcopy(state.activity_log),
            "gpa_history": gpa_history,
            "notices": pdata.default_notices(),
            "todos": [t.model_dump() for t in state.todos],
            "ledger_preview": deepcopy(fees["ledger"]),
        }

    @portal_app.get("/api/portal/courses")
    def get_courses() -> dict[str, object]:
        """Return enrolled Fall 2026 courses with 75% safe-margin metrics."""
        return {
            "semester": "Fall 2026",
            "attendance_threshold": pdata.ATTENDANCE_THRESHOLD,
            "courses": [course.model_dump() for course in state.courses],
        }

    @portal_app.get("/api/portal/elms/{course_code}")
    def get_elms_topics(course_code: str) -> dict[str, object]:
        """Return ELMS course topics for a registered Fall 2026 course."""
        clean_code = course_code.strip().upper()
        course = state.course_map.get(clean_code)
        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Course '{course_code}' not found.",
            )
        return {
            "course": course.model_dump(),
            "topics": deepcopy(state.elms_topics.get(clean_code, [])),
        }

    @portal_app.get("/api/portal/timetable")
    def get_timetable() -> dict[str, object]:
        """Return weekly class & lab timetable."""
        return {
            "semester": "Fall 2026",
            "slots": pdata.default_timetable(),
        }

    @portal_app.get("/api/portal/assessments")
    def get_assessments() -> dict[str, object]:
        """Return Assessment Result rows and available filter options."""
        return {
            "sessions": ["Fall 2026", "Spring 2026", "Spring 2025"],
            "courses": [
                {"code": c.code, "label": f"{c.title} ({c.code})"}
                for c in state.courses
            ],
            "records": pdata.default_assessments(),
        }

    @portal_app.get("/api/portal/seating")
    def get_seating_plan() -> dict[str, object]:
        """Return Final Term Exam Seating Plan."""
        return {
            "semester": "Fall 2026",
            "seating": pdata.default_seating_plan(),
        }

    @portal_app.get("/api/portal/roadmap")
    def get_roadmap() -> dict[str, object]:
        """Return BS-SE degree Road Map and PLO Attainment records."""
        return pdata.default_roadmap_and_plo()

    @portal_app.get("/api/portal/fees")
    def get_fees() -> dict[str, object]:
        """Return Fall 2026 fee challan and eDU SMARTZ general ledger."""
        return deepcopy(pdata.default_fees())

    @portal_app.get("/api/portal/transcript")
    def get_transcript() -> dict[str, object]:
        """Return historical semester grades and current enrollment."""
        transcript = deepcopy(pdata.default_transcript())
        transcript["current_courses"] = [
            course.model_dump() for course in state.courses
        ]
        return transcript


def _register_feature_routes(portal_app: FastAPI, state: PortalState) -> None:
    """Register What-If CGPA simulator, Lab Tracker, and Todo CRUD routes."""

    @portal_app.post("/api/portal/simulate-gpa")
    def simulate_gpa(payload: SimulateGpaRequest) -> dict[str, object]:
        """Compute projected SGPA & CGPA from What-If course letter grades."""
        unknown_codes = [
            code for code in payload.grades if code not in state.course_map
        ]
        if unknown_codes:
            joined = ", ".join(sorted(unknown_codes))
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown course code(s): {joined}.",
            )

        total_credits = 0
        total_quality_points = 0.0
        breakdown: list[dict[str, object]] = []

        for code, course in state.course_map.items():
            chosen_grade = payload.grades.get(code, course.current_grade)
            clean_grade = chosen_grade.strip().upper()
            if clean_grade not in pdata.GRADE_POINTS:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Unsupported grade '{chosen_grade}' for {code}.",
                )
            pts = pdata.GRADE_POINTS[clean_grade]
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

        projected_sgpa = round(total_quality_points / total_credits, 2)
        prior_points = pdata.PRIOR_CGPA * pdata.PRIOR_CREDITS
        projected_cgpa = round(
            (prior_points + total_quality_points)
            / (pdata.PRIOR_CREDITS + total_credits),
            2,
        )
        delta_cgpa = round(projected_cgpa - pdata.PRIOR_CGPA, 2)
        return {
            "projected_sgpa": projected_sgpa,
            "projected_cgpa": projected_cgpa,
            "prior_cgpa": pdata.PRIOR_CGPA,
            "delta_cgpa": delta_cgpa,
            "total_semester_credits": total_credits,
            "total_cumulative_credits": pdata.PRIOR_CREDITS + total_credits,
            "projected_standing": _determine_standing(projected_cgpa),
            "breakdown": breakdown,
        }

    @portal_app.get("/api/portal/labs")
    def get_labs() -> dict[str, object]:
        """Return CSE-301 Lab 1-11 submission tracker records."""
        completed = sum(1 for item in state.labs if item.status == "Completed")
        return {
            "course_code": "CSE-301",
            "completed_count": completed,
            "total_count": len(state.labs),
            "labs": [lab.model_dump() for lab in state.labs],
        }

    @portal_app.patch("/api/portal/labs/{lab_id}")
    def update_lab(
        lab_id: int,
        payload: LabUpdateRequest,
    ) -> dict[str, object]:
        """Update status and optional notes for a CSE-301 lab."""
        lab = state.lab_map.get(lab_id)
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
        completed = sum(1 for item in state.labs if item.status == "Completed")
        return {
            "lab": lab.model_dump(),
            "completed_count": completed,
            "total_count": len(state.labs),
        }

    @portal_app.get("/api/portal/todos")
    def get_todos() -> dict[str, object]:
        """Return interactive eDU SMARTZ Todo List items."""
        return {"todos": [item.model_dump() for item in state.todos]}

    @portal_app.post("/api/portal/todos", status_code=status.HTTP_201_CREATED)
    def create_todo(payload: TodoCreateRequest) -> dict[str, object]:
        """Create a new task in the student Todo List."""
        next_id = max((item.todo_id for item in state.todos), default=0) + 1
        created = TodoRecord(
            todo_id=next_id,
            task=payload.task.strip(),
            due_date=payload.due_date.strip(),
            created_date=datetime.now(timezone.utc).strftime("%d-%b-%Y"),
            active=payload.active,
            status=payload.status,
            priority=payload.priority,
        )
        state.todos.insert(0, created)
        return {
            "todo": created.model_dump(),
            "todos": [item.model_dump() for item in state.todos],
        }

    @portal_app.delete("/api/portal/todos/{todo_id}")
    def delete_todo(todo_id: int) -> dict[str, object]:
        """Remove a task from the student Todo List by ID."""
        for idx, item in enumerate(state.todos):
            if item.todo_id == todo_id:
                state.todos.pop(idx)
                return {
                    "deleted_id": todo_id,
                    "todos": [t.model_dump() for t in state.todos],
                }
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo item {todo_id} not found.",
        )


def create_app() -> FastAPI:
    """Create and configure the UITU eDU SMARTZ Student Portal FastAPI app."""
    portal_app = FastAPI(
        title="UITU Student Portal (eDU SMARTZ Replica)",
        version="2.0.0",
        description=(
            "CSE-301 Lab 10 faithful eDU SMARTZ UITU Student Portal replica "
            "with interactive CGPA Simulator, 75% Attendance Margin "
            "Calculator, Chronological Timetable, Lab Tracker, and Dark Mode."
        ),
    )
    courses = _build_courses()
    labs = _build_labs()
    state = PortalState(
        student=pdata.default_student_profile(),
        courses=courses,
        course_map={c.code: c for c in courses},
        labs=labs,
        lab_map={lab.lab_id: lab for lab in labs},
        todos=_build_todos(),
        elms_topics=pdata.default_elms_topics(),
        activity_log=pdata.default_activity(),
    )
    portal_app.mount(
        "/static",
        StaticFiles(directory=str(STATIC_DIR)),
        name="static",
    )
    _register_core_routes(portal_app, state)
    _register_feature_routes(portal_app, state)
    return portal_app


app = create_app()


def main() -> None:
    """Run the UITU eDU SMARTZ Student Portal via Uvicorn."""
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")


if __name__ == "__main__":
    main()
