# UITU Student Portal — CSE-301 Lab 10 (GUI Development using AI)

**Student Name:** Muzammil Ahmed  
**Student ID:** `24sp-038-se`  
**Course:** CSE-301 Software Construction and Development (Fall 2026)  
**Department:** Department of Computer Science, UIT University  

---

## 1. Gen-AI Tool & Prompt Engineering Workflow

- **Gen-AI Tool Used:** Antigravity Coding Agent (Gemini)
- **Architectural Guardrails & Multi-Prompt Workflow:**
  1. **Architecture Reuse (`temu-clone`)**: Reused `temu-clone`'s offline-resilient **FastAPI + Pure HTML5/CSS3/Vanilla ES Modules** stack with **zero external CDNs**, local SVG iconography, and relative `Path(__file__).resolve().parent / "static"` path resolution so the server boots reliably from any working directory.
  2. **Strict Security & XSS Guardrails**: Enforced safe DOM rendering in `static/app.js` using `document.createElement` and `textContent` exclusively (zero unsafe `innerHTML` with dynamic data), plus strict Pydantic v2 request validation in `app.py`.
  3. **Code Quality Compliance (Lab 5)**: Enforced `<= 79` character line limits (`flake8`), strict type annotations (`mypy`), clean modular design (`pylint`), and zero security defects (`bandit`).
  4. **Responsive & Accessible UI**: Built semantic `<table>` regions, keyboard-accessible `role="tablist"` navigation, `<meta name="color-scheme" content="light dark">` FOUC-free theme switching, and mobile responsiveness (`390x844` with zero horizontal overflow).

---

## 2. Replicated UITU Student Portal Features

1. **Student Authentication & Demo Sign-In (`POST /api/auth/login`)**:
   - Sign-in view validating `24sp-038-se` / `uitu2026` with a 1-click Demo Sign-In button for `Muzammil Ahmed` (`BS Software Engineering`, `Fall 2026`).
2. **Academic Overview Dashboard (`GET /api/portal/overview`)**:
   - Displays Student Identity Banner, Cumulative CGPA (`3.54`), Prior SGPA (`3.62`), Earned vs. Registered Credit Hours, Fee Status, Active Attendance Alert counter, and University Notices.
3. **Registered Courses & Attendance Tracker (`GET /api/portal/courses`)**:
   - Lists Fall 2026 courses including `CSE-301 Software Construction and Development`, credit hours, instructors, attendance progress bars, and an automatic `< 75% Warning` badge (`SWE-302` at `71.0%`).
4. **Weekly Timetable & Fee Challan / Ledger (`GET /api/portal/timetable`, `GET /api/portal/fees`)**:
   - Monday–Friday class & lab schedule alongside Fall 2026 Fee Challan `#UITU-2026-84102` breakdown and semester payment ledger.
5. **Exam Results & Official Transcript (`GET /api/portal/transcript`)**:
   - Complete semester-by-semester grade history (`Spring 2024` through `Spring 2026`) with UITU GPA scale and `@media print` support.

---

## 3. Added Desired Features

1. **Interactive "What-If" CGPA Simulator (`POST /api/portal/simulate-gpa`)**:
   - Allows students to test target letter grades (`A` through `F`) across all Fall 2026 courses or apply quick presets (`Target 4.0`, `Current Estimate`, `Safe B Plan`).
   - Backend computes exact credit-weighted `projected_sgpa`, `projected_cgpa`, `delta_cgpa`, academic standing (`Chancellor's Honor Roll`, `Dean's Honor List`, etc.), and per-course quality points in real time.
2. **CSE-301 Lab Submission Tracker (Labs 1–11) (`GET /api/portal/labs`, `PATCH /api/portal/labs/{lab_id}`)**:
   - Interactive checklist tracking all 11 CSE-301 labs, deliverables, completion progress bar, live status transitions (`Completed`, `In Progress`, `Pending`), and submission notes synced with the backend.
3. **Light/Dark Theme Toggle & Print Transcript / Challan**:
   - Instant Light/Dark UITU Portal mode toggle persisted in `localStorage` without flash of unstyled content, plus dedicated print buttons for Official Transcript and Fee Challan views.

---

## 4. Running & Verifying Locally

From `/mnt/hgfs/My files/SDC project`:

```bash
# 1. Start the UITU Student Portal server (default port 8010)
"temu-clone/.venv/bin/python" "MY SDC LABS/lab 10/app.py"
# Open http://127.0.0.1:8010 in a browser

# 2. Run automated unit & API integration tests
"temu-clone/.venv/bin/python" -m unittest discover -s "MY SDC LABS/lab 10" -v

# 3. Run Lab 5 static analysis checks
"temu-clone/.venv/bin/flake8" --max-line-length=79 "MY SDC LABS/lab 10"
"temu-clone/.venv/bin/pylint" --rcfile="temu-clone/.pylintrc" "MY SDC LABS/lab 10"
"temu-clone/.venv/bin/mypy" --config-file="temu-clone/pyproject.toml" "MY SDC LABS/lab 10"
"temu-clone/.venv/bin/bandit" -c "temu-clone/pyproject.toml" -r "MY SDC LABS/lab 10"
```
