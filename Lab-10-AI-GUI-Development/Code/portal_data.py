"""Default datasets for the CSE-301 Lab 10 UITU eDU SMARTZ Student Portal.

Separates privacy-safe Fall 2026 academic fixtures from FastAPI route logic
so both modules stay concise, readable, and compliant with Lab 5 static
analysis thresholds.
"""

from __future__ import annotations

from typing import Final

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
DEGREE_TOTAL_CREDITS: Final[int] = 130
PRIOR_CGPA: Final[float] = 3.54
PRIOR_SGPA: Final[float] = 3.62


def default_student_profile() -> dict[str, object]:
    """Return privacy-safe UITU eDU SMARTZ profile for Muzammil Ahmed."""
    return {
        "student_id": "24sp-038-se",
        "student_id_display": "24SP-038-SE",
        "enrollment_no": "UITU-24SP-DEMO-0038",
        "name": "Muzammil Ahmed",
        "initials": "M",
        "program": "BS Software Engineering",
        "program_structure": "BS-Software Engineering-4Yr (Fall 2024)",
        "semester": "Fall 2026",
        "semester_detail": "Fall 2026 (5th Semester)",
        "section": "A",
        "status": "Active",
        "advisor": "Dr. Kamran Siddiqui",
        "email": "24sp-038-se@uitu.edu.pk",
        "campus": "UIT University Main Campus, Gulshan-e-Iqbal",
        "cgpa": PRIOR_CGPA,
        "prior_sgpa": PRIOR_SGPA,
        "earned_credits": PRIOR_CREDITS,
        "total_degree_credits": DEGREE_TOTAL_CREDITS,
        "degree_completion_pct": round(
            (PRIOR_CREDITS / DEGREE_TOTAL_CREDITS) * 100.0, 1
        ),
        "registered_credits": 17,
        "current_balance": 0.0,
        "loan_deferment": 0.0,
        "fee_status": "Paid (Verified)",
        "today_label": "Friday, Dec 18 2026",
    }


def default_raw_courses() -> list[dict[str, object]]:
    """Return Fall 2026 enrolled courses modeled after UITU BS-SE."""
    return [
        {
            "code": "CSE-301",
            "section_code": "Fall 2026-24SP-BS SE-CSE-301-A-8759",
            "title": "Software Construction and Development",
            "credits": 3,
            "instructor": "Usman Waheed",
            "room": "COMPUTING LAB-LIBRARY",
            "scheduled_classes": 30,
            "classes_held": 24,
            "classes_attended": 22,
            "current_grade": "A",
            "schedule_slot": "Thu 15:30 - 16:25, Thu 16:30 - 17:25",
        },
        {
            "code": "CSE-301P",
            "section_code": "Fall 2026-24SP-BS SE-CSE-301(P)-A-8752",
            "title": "Software Construction and Development (Lab)",
            "credits": 1,
            "instructor": "Talha Ahmed",
            "room": "Communication System Lab",
            "scheduled_classes": 15,
            "classes_held": 12,
            "classes_attended": 11,
            "current_grade": "A",
            "schedule_slot": "Mon 14:30 - 17:25",
        },
        {
            "code": "CSC-315",
            "section_code": "Fall 2026-24SP-BS SE-CSC-315-A-8750",
            "title": "Data Warehousing and Data Mining",
            "credits": 3,
            "instructor": "Syed Imran Jami",
            "room": "COMPUTING LAB-IV, R-303",
            "scheduled_classes": 42,
            "classes_held": 32,
            "classes_attended": 27,
            "current_grade": "A-",
            "schedule_slot": "Mon 11:30 - 12:25, Thu 13:30 - 15:25",
        },
        {
            "code": "CNS-302",
            "section_code": "Fall 2026-24SP-BS SE-CNS-302-A-8755",
            "title": "Information Security",
            "credits": 3,
            "instructor": "Fauzan Saeed",
            "room": "R-301",
            "scheduled_classes": 45,
            "classes_held": 36,
            "classes_attended": 32,
            "current_grade": "B+",
            "schedule_slot": "Thu 08:30 - 11:25",
        },
        {
            "code": "CSC-302",
            "section_code": "Fall 2026-24SP-BS SE-CSC-302-A-8760",
            "title": "Parallel & Distributed Computing",
            "credits": 4,
            "instructor": "Shaukat Wasi",
            "room": "COMPUTING LAB-II",
            "scheduled_classes": 48,
            "classes_held": 35,
            "classes_attended": 25,
            "current_grade": "B",
            "schedule_slot": "Sat 08:30 - 11:25",
        },
        {
            "code": "MGT-201",
            "section_code": "Fall 2026-24SP-BS SE-MGT-201-A-8764",
            "title": "Principles of Management",
            "credits": 3,
            "instructor": "Syed Hafeez-ur-Rahman",
            "room": "R-202, R-301",
            "scheduled_classes": 42,
            "classes_held": 30,
            "classes_attended": 25,
            "current_grade": "B+",
            "schedule_slot": "Sat 12:30 - 15:25",
        },
    ]


def default_elms_topics() -> dict[str, list[dict[str, object]]]:
    """Return ELMS course topics matching eDU SMARTZ ELMSTopic cards."""
    return {
        "CSE-301": [
            {
                "week": "Week 10",
                "title": "GUI Development using AI & Modern Web Architecture",
                "created_date": "11-Dec-2026 10:15",
                "material_available": True,
                "assignment_available": True,
                "announcement_available": True,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "Lab 10 brief: Replicate UITU Student Portal using "
                    "Gen-AI and add custom interactive features."
                ),
            },
            {
                "week": "Week 09",
                "title": "Test-Driven Development (Red-Green-Refactor)",
                "created_date": "04-Dec-2026 09:40",
                "material_available": True,
                "assignment_available": True,
                "announcement_available": False,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "Python unittest framework, assertions, fixtures, and "
                    "ShoppingCart TDD case study."
                ),
            },
            {
                "week": "Week 07",
                "title": "Concurrent Programming: Threads, Processes & IPC",
                "created_date": "20-Nov-2026 14:20",
                "material_available": True,
                "assignment_available": False,
                "announcement_available": True,
                "exam_available": False,
                "online_class_available": True,
                "material_summary": (
                    "Python GIL behavior, multiprocessing vs threading "
                    "benchmarks, and Value+Lock IPC."
                ),
            },
        ],
        "CSE-301P": [
            {
                "week": "Week 11",
                "title": "Git & GitHub Repository Structure (SCD-Labs)",
                "created_date": "15-Dec-2026 14:35",
                "material_available": True,
                "assignment_available": True,
                "announcement_available": True,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "Standardized SCD-Labs repository layout, branching, "
                    "pull requests, and semantic tags."
                ),
            },
        ],
        "CSC-315": [
            {
                "week": "Week 01",
                "title": "Introductory topics on Data Warehousing and Mining",
                "created_date": "17-Sep-2026 09:31",
                "material_available": True,
                "assignment_available": False,
                "announcement_available": False,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "OLTP vs OLAP architectures, star & snowflake schemas, "
                    "and ETL pipeline fundamentals."
                ),
            },
            {
                "week": "Week 08",
                "title": "Association Rules & Frequent Pattern Mining",
                "created_date": "19-Nov-2026 11:05",
                "material_available": True,
                "assignment_available": True,
                "announcement_available": False,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "Apriori algorithm, FP-Growth trees, support and "
                    "confidence pruning metrics."
                ),
            },
        ],
        "CNS-302": [
            {
                "week": "Week 06",
                "title": "Symmetric & Asymmetric Cryptography (AES, RSA)",
                "created_date": "29-Oct-2026 08:45",
                "material_available": True,
                "assignment_available": True,
                "announcement_available": False,
                "exam_available": True,
                "online_class_available": False,
                "material_summary": (
                    "Block cipher modes, key exchange protocols, and "
                    "digital signature verification."
                ),
            },
        ],
        "CSC-302": [
            {
                "week": "Week 09",
                "title": "Message Passing Interface (MPI) & MapReduce",
                "created_date": "05-Dec-2026 08:50",
                "material_available": True,
                "assignment_available": True,
                "announcement_available": True,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "Distributed barrier synchronization, collective scatter "
                    "/ gather, and Amdahl's Law scaling."
                ),
            },
        ],
        "MGT-201": [
            {
                "week": "Week 07",
                "title": "Organizational Strategy & Agile Team Leadership",
                "created_date": "21-Nov-2026 12:40",
                "material_available": True,
                "assignment_available": False,
                "announcement_available": True,
                "exam_available": False,
                "online_class_available": False,
                "material_summary": (
                    "Decision frameworks, stakeholder alignment, and KPI "
                    "governance in engineering teams."
                ),
            },
        ],
    }


def default_activity() -> list[dict[str, str]]:
    """Return My Activity timeline items matching eDU SMARTZ dashboard."""
    return [
        {
            "time": "18-12 23:45",
            "detail": "Login Details : Student Logged In (eDU SMARTZ)",
            "accent": "primary",
        },
        {
            "time": "18-12 18:10",
            "detail": "Lab Tracker : Updated CSE-301 Labs 7-11 checklist",
            "accent": "success",
        },
        {
            "time": "16-12 14:22",
            "detail": "ELMS Topics : Accessed CSE-301 Week 10 Material",
            "accent": "info",
        },
        {
            "time": "14-12 09:05",
            "detail": "Attendance Alert : CSC-302 fell below 75% threshold",
            "accent": "danger",
        },
        {
            "time": "10-12 11:30",
            "detail": "Fee Ledger : Fall 2026 Tuition Challan Verified",
            "accent": "warning",
        },
    ]


def default_notices() -> list[dict[str, str]]:
    """Return campus and departmental announcements."""
    return [
        {
            "id": "NTC-2026-14",
            "date": "18-Dec-2026",
            "category": "Academics",
            "title": "CSE-301 Labs 7-11 Final Submission Window",
            "detail": (
                "Upload completed Lab 7-11 Python artifacts and .docx "
                "reports before December 24, 2026."
            ),
        },
        {
            "id": "NTC-2026-11",
            "date": "14-Dec-2026",
            "category": "Attendance",
            "title": "Minimum 75% Attendance Advisory",
            "detail": (
                "Students below 75% in any registered course must meet "
                "their faculty advisor prior to final examinations."
            ),
        },
        {
            "id": "NTC-2026-09",
            "date": "10-Dec-2026",
            "category": "Examinations",
            "title": "Fall 2026 Final Term Admit Cards Released",
            "detail": (
                "Admit cards and lab admit cards are available under "
                "Exam -> Print Admit Card for cleared accounts."
            ),
        },
    ]


def default_timetable() -> list[dict[str, str]]:
    """Return weekly Fall 2026 class and lab slots."""
    return [
        {
            "day": "Monday",
            "time": "11:30 - 12:25",
            "code": "CSC-315",
            "section_code": "Fall 2026-24SP-BS SE-CSC-315-A-8750",
            "title": "Data Warehousing and Data Mining",
            "room": "R-303",
            "instructor": "Syed Imran Jami",
        },
        {
            "day": "Monday",
            "time": "14:30 - 17:25",
            "code": "CSE-301P",
            "section_code": "Fall 2026-24SP-BS SE-CSE-301(P)-A-8752",
            "title": "Software Construction and Development (Lab)",
            "room": "Communication System Lab",
            "instructor": "Talha Ahmed",
        },
        {
            "day": "Thursday",
            "time": "08:30 - 09:25",
            "code": "CNS-302",
            "section_code": "Fall 2026-24SP-BS SE-CNS-302-A-8755",
            "title": "Information Security",
            "room": "R-301",
            "instructor": "Fauzan Saeed",
        },
        {
            "day": "Thursday",
            "time": "09:30 - 11:25",
            "code": "CNS-302",
            "section_code": "Fall 2026-24SP-BS SE-CNS-302-A-8755",
            "title": "Information Security",
            "room": "R-301",
            "instructor": "Fauzan Saeed",
        },
        {
            "day": "Thursday",
            "time": "13:30 - 15:25",
            "code": "CSC-315",
            "section_code": "Fall 2026-24SP-BS SE-CSC-315-A-8750",
            "title": "Data Warehousing and Data Mining",
            "room": "COMPUTING LAB-IV",
            "instructor": "Syed Imran Jami",
        },
        {
            "day": "Thursday",
            "time": "15:30 - 17:25",
            "code": "CSE-301",
            "section_code": "Fall 2026-24SP-BS SE-CSE-301-A-8759",
            "title": "Software Construction and Development",
            "room": "COMPUTING LAB-LIBRARY",
            "instructor": "Usman Waheed",
        },
        {
            "day": "Saturday",
            "time": "08:30 - 11:25",
            "code": "CSC-302",
            "section_code": "Fall 2026-24SP-BS SE-CSC-302-A-8760",
            "title": "Parallel & Distributed Computing",
            "room": "COMPUTING LAB-II",
            "instructor": "Shaukat Wasi",
        },
        {
            "day": "Saturday",
            "time": "12:30 - 15:25",
            "code": "MGT-201",
            "section_code": "Fall 2026-24SP-BS SE-MGT-201-A-8764",
            "title": "Principles of Management",
            "room": "R-202, R-301",
            "instructor": "Syed Hafeez-ur-Rahman",
        },
    ]


def default_assessments() -> list[dict[str, object]]:
    """Return Assessment Result rows matching eDU SMARTZ 8-column grid."""
    return [
        {
            "session": "Fall 2026",
            "assessment_type": "Midterm Exam",
            "assessment": "Midterm Evaluation",
            "course_code": "CSE-301",
            "course_label": "Software Construction & Dev (CSE-301)",
            "section_code": "CSE-301-A-8759",
            "teacher": "Usman Waheed",
            "total_marks": 30,
            "passing_marks": 15,
            "obtained_marks": 27.5,
        },
        {
            "session": "Fall 2026",
            "assessment_type": "Quiz",
            "assessment": "Quiz 02 - Concurrency & ADTs",
            "course_code": "CSE-301",
            "course_label": "Software Construction & Dev (CSE-301)",
            "section_code": "CSE-301-A-8759",
            "teacher": "Usman Waheed",
            "total_marks": 10,
            "passing_marks": 5,
            "obtained_marks": 9.5,
        },
        {
            "session": "Fall 2026",
            "assessment_type": "Lab Assessment",
            "assessment": "Labs 01-06 Portfolio",
            "course_code": "CSE-301P",
            "course_label": "SCD Lab (CSE-301P)",
            "section_code": "CSE-301(P)-A-8752",
            "teacher": "Talha Ahmed",
            "total_marks": 25,
            "passing_marks": 12.5,
            "obtained_marks": 24.0,
        },
        {
            "session": "Fall 2026",
            "assessment_type": "Midterm Exam",
            "assessment": "Midterm Paper",
            "course_code": "CSC-315",
            "course_label": "Data Warehousing & Mining (CSC-315)",
            "section_code": "CSC-315-A-8750",
            "teacher": "Syed Imran Jami",
            "total_marks": 30,
            "passing_marks": 15,
            "obtained_marks": 25.0,
        },
        {
            "session": "Fall 2026",
            "assessment_type": "Midterm Exam",
            "assessment": "Midterm Paper",
            "course_code": "CNS-302",
            "course_label": "Information Security (CNS-302)",
            "section_code": "CNS-302-A-8755",
            "teacher": "Fauzan Saeed",
            "total_marks": 30,
            "passing_marks": 15,
            "obtained_marks": 24.0,
        },
        {
            "session": "Fall 2026",
            "assessment_type": "Assignment",
            "assessment": "MPI Cluster Scaling Report",
            "course_code": "CSC-302",
            "course_label": "Parallel & Distributed Computing (CSC-302)",
            "section_code": "CSC-302-A-8760",
            "teacher": "Shaukat Wasi",
            "total_marks": 15,
            "passing_marks": 7.5,
            "obtained_marks": 12.5,
        },
        {
            "session": "Fall 2026",
            "assessment_type": "Case Study",
            "assessment": "Agile Governance Brief",
            "course_code": "MGT-201",
            "course_label": "Principles of Management (MGT-201)",
            "section_code": "MGT-201-A-8764",
            "teacher": "Syed Hafeez-ur-Rahman",
            "total_marks": 15,
            "passing_marks": 7.5,
            "obtained_marks": 13.0,
        },
    ]


def default_seating_plan() -> list[dict[str, str]]:
    """Return Exam Seating Plan rows matching eDU SMARTZ 6-column table."""
    return [
        {
            "exam_date": "28-Dec-2026",
            "start_time": "09:00 AM",
            "end_time": "12:00 PM",
            "course": "Software Construction and Development (CSE-301)",
            "room": "AUD-01 (Main Block)",
            "seat_no": "R4 C3",
        },
        {
            "exam_date": "30-Dec-2026",
            "start_time": "09:00 AM",
            "end_time": "12:00 PM",
            "course": "Data Warehousing and Data Mining (CSC-315)",
            "room": "R-303",
            "seat_no": "R2 C5",
        },
        {
            "exam_date": "02-Jan-2027",
            "start_time": "02:00 PM",
            "end_time": "05:00 PM",
            "course": "Information Security (CNS-302)",
            "room": "R-301",
            "seat_no": "R3 C2",
        },
        {
            "exam_date": "04-Jan-2027",
            "start_time": "09:00 AM",
            "end_time": "12:00 PM",
            "course": "Parallel & Distributed Computing (CSC-302)",
            "room": "COMPUTING LAB-II",
            "seat_no": "R1 C6",
        },
        {
            "exam_date": "06-Jan-2027",
            "start_time": "02:00 PM",
            "end_time": "05:00 PM",
            "course": "Principles of Management (MGT-201)",
            "room": "R-202",
            "seat_no": "R5 C1",
        },
    ]


def default_fees() -> dict[str, object]:
    """Return demo eDU SMARTZ general ledger and Fall 2026 challan."""
    return {
        "current_balance": 0.0,
        "loan_deferment": 0.0,
        "current_challan": {
            "challan_no": "UITU-2026-84102",
            "semester": "Fall 2026",
            "issue_date": "18-Aug-2026",
            "due_date": "10-Sep-2026",
            "paid_date": "04-Sep-2026",
            "status": "Paid",
            "bank": "Meezan Bank Ltd. (Demo Challan)",
            "breakdown": [
                {
                    "item": "Tuition Fee (17 Credit Hours)",
                    "amount_pkr": 127500,
                },
                {"item": "Computing & Lab Facilities Fee", "amount_pkr": 9500},
                {"item": "Semester Examination & LMS Fee", "amount_pkr": 5000},
                {"item": "Merit Scholarship Adjustment", "amount_pkr": -15000},
            ],
            "total_pkr": 127000,
        },
        "ledger": [
            {
                "description": "Online Deposit (UITU-2026-84102) Demo Bank",
                "fee_nature": "Tuition Receipt",
                "session": "Fall 2026",
                "date": "04 Sep 2026",
                "charging": 0,
                "amount": -127000,
                "current_balance": 0,
                "semester": "Fall 2026",
                "challan_no": "UITU-2026-84102",
                "amount_pkr": 127000,
                "status": "Paid",
                "paid_on": "2026-09-04",
            },
            {
                "description": "Fee Structure (17 Cr. Hrs + Lab)",
                "fee_nature": "Tuition Fee",
                "session": "Fall 2026",
                "date": "18 Aug 2026",
                "charging": 127000,
                "amount": 0,
                "current_balance": 127000,
                "semester": "Fall 2026",
                "challan_no": "UITU-2026-84102",
                "amount_pkr": 127000,
                "status": "Billed",
                "paid_on": "2026-08-18",
            },
            {
                "description": "Online Deposit (UITU-2026-61240) Demo Bank",
                "fee_nature": "Tuition Receipt",
                "session": "Spring 2026",
                "date": "08 Feb 2026",
                "charging": 0,
                "amount": -124500,
                "current_balance": 0,
                "semester": "Spring 2026",
                "challan_no": "UITU-2026-61240",
                "amount_pkr": 124500,
                "status": "Paid",
                "paid_on": "2026-02-08",
            },
            {
                "description": "Fee Structure (17 Cr. Hrs)",
                "fee_nature": "Tuition Fee",
                "session": "Spring 2026",
                "date": "22 Jan 2026",
                "charging": 124500,
                "amount": 0,
                "current_balance": 124500,
                "semester": "Spring 2026",
                "challan_no": "UITU-2026-61240",
                "amount_pkr": 124500,
                "status": "Billed",
                "paid_on": "2026-01-22",
            },
            {
                "description": "Online Deposit (UITU-2025-49811) Demo Bank",
                "fee_nature": "Tuition Receipt",
                "session": "Fall 2025",
                "date": "05 Sep 2025",
                "charging": 0,
                "amount": -119000,
                "current_balance": 0,
                "semester": "Fall 2025",
                "challan_no": "UITU-2025-49811",
                "amount_pkr": 119000,
                "status": "Paid",
                "paid_on": "2025-09-05",
            },
        ],
    }


def _sem_course(
    code: str,
    title: str,
    credit_hrs: int,
    grade: str,
    points: float,
) -> dict[str, object]:
    """Construct one historical transcript course row."""
    return {
        "code": code,
        "title": title,
        "credits": credit_hrs,
        "grade": grade,
        "points": points,
    }


def default_transcript() -> dict[str, object]:
    """Return historical semester transcript and GPA progression."""
    return {
        "cumulative_cgpa": PRIOR_CGPA,
        "earned_credits": PRIOR_CREDITS,
        "program": "(BS) - Software Engineering - 4Yr",
        "academic_standing": "Good Standing (Dean's List Eligible)",
        "semesters": [
            {
                "term": "Spring 2024",
                "sgpa": 3.42,
                "cgpa": 3.42,
                "credits": 17,
                "courses": [
                    _sem_course("CSC-101", "Programming Fundamentals", 4,
                                "A-", 3.7),
                    _sem_course("CSC-102", "Discrete Structures", 3,
                                "B+", 3.3),
                    _sem_course("MTH-101", "Calculus & Analytical Geometry", 3,
                                "B+", 3.3),
                    _sem_course("ENG-101", "Functional English", 3, "A-", 3.7),
                    _sem_course("PHY-101", "Applied Physics", 4, "B", 3.0),
                ],
            },
            {
                "term": "Fall 2024",
                "sgpa": 3.51,
                "cgpa": 3.47,
                "credits": 17,
                "courses": [
                    _sem_course("CSC-103", "Object Oriented Programming", 4,
                                "A", 4.0),
                    _sem_course("SWE-101", "Intro to Software Engineering", 3,
                                "A-", 3.7),
                    _sem_course("MTH-104", "Linear Algebra", 3, "B+", 3.3),
                    _sem_course("CSC-105", "Digital Logic Design", 4,
                                "B", 3.0),
                    _sem_course("HUM-102", "Communication Skills", 3,
                                "B+", 3.3),
                ],
            },
            {
                "term": "Spring 2025",
                "sgpa": 3.60,
                "cgpa": 3.51,
                "credits": 17,
                "courses": [
                    _sem_course("CSC-201", "Data Structures & Algorithms", 4,
                                "A-", 3.7),
                    _sem_course("SWE-202", "Software Requirement Engg", 3,
                                "A", 4.0),
                    _sem_course("CSC-204", "Database Management Systems", 4,
                                "B+", 3.3),
                    _sem_course("MTH-202", "Probability & Statistics", 3,
                                "B+", 3.3),
                    _sem_course("CSC-206", "Computer Org & Assembly", 3,
                                "A-", 3.7),
                ],
            },
            {
                "term": "Spring 2026",
                "sgpa": 3.62,
                "cgpa": 3.54,
                "credits": 17,
                "courses": [
                    _sem_course("CSC-210", "Design & Analysis of Algos", 3,
                                "A-", 3.7),
                    _sem_course("SWE-205", "Human Computer Interaction", 3,
                                "A", 4.0),
                    _sem_course("CSC-212", "Web Engineering", 4, "A", 4.0),
                    _sem_course("SWE-208", "Software Quality Engineering", 3,
                                "B+", 3.3),
                    _sem_course("CSC-214", "Artificial Intelligence", 4,
                                "B", 3.0),
                ],
            },
        ],
    }


def default_roadmap_and_plo() -> dict[str, object]:
    """Return degree Road Map categories and PLO Attainment matrix."""
    return {
        "earned_credits": PRIOR_CREDITS,
        "total_credits": DEGREE_TOTAL_CREDITS,
        "categories": [
            {
                "category": "Computing Core",
                "courses": [
                    {
                        "session": "Spring 2024",
                        "code": "CSC-101",
                        "title": "Programming Fundamentals",
                        "prereq": "None",
                        "status": "Completed",
                        "credits": 4,
                    },
                    {
                        "session": "Fall 2024",
                        "code": "CSC-103",
                        "title": "Object Oriented Programming",
                        "prereq": "CSC-101 (Passed)",
                        "status": "Completed",
                        "credits": 4,
                    },
                    {
                        "session": "Spring 2025",
                        "code": "CSC-201",
                        "title": "Data Structures and Algorithms",
                        "prereq": "CSC-103 (Passed)",
                        "status": "Completed",
                        "credits": 4,
                    },
                    {
                        "session": "Fall 2026",
                        "code": "CNS-302",
                        "title": "Information Security",
                        "prereq": "CSC-204 (Passed)",
                        "status": "In Progress",
                        "credits": 3,
                    },
                ],
            },
            {
                "category": "Software Engineering Core",
                "courses": [
                    {
                        "session": "Spring 2025",
                        "code": "SWE-202",
                        "title": "Software Requirement Engineering",
                        "prereq": "SWE-101 (Passed)",
                        "status": "Completed",
                        "credits": 3,
                    },
                    {
                        "session": "Fall 2026",
                        "code": "CSE-301",
                        "title": "Software Construction and Development",
                        "prereq": "SWE-202 (Passed)",
                        "status": "In Progress",
                        "credits": 4,
                    },
                    {
                        "session": "Spring 2027",
                        "code": "SWE-310",
                        "title": "Software Project Management",
                        "prereq": "CSE-301 (Pending)",
                        "status": "Remaining",
                        "credits": 3,
                    },
                ],
            },
            {
                "category": "SE Domain Electives",
                "courses": [
                    {
                        "session": "Fall 2026",
                        "code": "CSC-315",
                        "title": "Data Warehousing and Data Mining",
                        "prereq": "CSC-204 (Passed)",
                        "status": "In Progress",
                        "credits": 3,
                    },
                    {
                        "session": "Fall 2026",
                        "code": "CSC-302",
                        "title": "Parallel & Distributed Computing",
                        "prereq": "CSC-201 (Passed)",
                        "status": "In Progress",
                        "credits": 4,
                    },
                ],
            },
        ],
        "plo_rows": [
            {
                "semester": "Semester V (Fall 2026)",
                "course": "CSE-301 Software Construction & Development",
                "faculty": "Usman Waheed",
                "credits": 4,
                "so1": 88.5,
                "so2": 91.0,
                "so3": 86.0,
                "so4": 92.5,
            },
            {
                "semester": "Semester V (Fall 2026)",
                "course": "CSC-315 Data Warehousing & Data Mining",
                "faculty": "Syed Imran Jami",
                "credits": 3,
                "so1": 82.0,
                "so2": 84.5,
                "so3": 79.0,
                "so4": 81.5,
            },
            {
                "semester": "Semester V (Fall 2026)",
                "course": "CNS-302 Information Security",
                "faculty": "Fauzan Saeed",
                "credits": 3,
                "so1": 80.0,
                "so2": 77.5,
                "so3": 85.0,
                "so4": 79.0,
            },
            {
                "semester": "Semester V (Fall 2026)",
                "course": "CSC-302 Parallel & Distributed Computing",
                "faculty": "Shaukat Wasi",
                "credits": 4,
                "so1": 74.0,
                "so2": 78.5,
                "so3": 76.0,
                "so4": 80.5,
            },
        ],
    }


def default_lab_specs() -> list[tuple[int, str, str, str, str]]:
    """Return canonical CSE-301 Lab 1-11 specifications."""
    return [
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
            "UITU eDU SMARTZ Replica + Added Features",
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
