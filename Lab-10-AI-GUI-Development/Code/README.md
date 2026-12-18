# CSE-301 Lab 10 — UITU Student Portal (`eDU SMARTZ` Replica + Added Features)

**Student:** Muzammil Ahmed (`24SP-038-SE`)  
**Course:** CSE-301 Software Construction and Development (Fall 2026)  
**Gen-AI Tool Used:** Antigravity Coding Agent (Gemini)

## Overview

This project faithfully replicates the real **UIT University `eDU SMARTZ` Student Portal** (`eduboard.uit.edu` — Metronic 7 light theme on `#EEF0F8` canvas, collapsible `265px` left sidebar with the circular blue UIT University emblem, coral-red `#F64E60` `My Stats` header overlapping 2×2 pastel KPI tiles, vibrant purple `#8950FC` `View` buttons, solid `#3699FF` uppercase table headers, and signature `4px` blue left-bordered form inputs), while introducing high-impact custom student productivity features directly addressing real `eDU SMARTZ` UX limitations.

It reuses `temu-clone`'s offline-resilient **FastAPI + Pure HTML5/CSS3/Vanilla ES Modules** architecture with zero external CDN dependencies and strict DOM safety (`document.createElement` / `textContent` / `createElementNS` only — zero dynamic `innerHTML`).

## Replicated `eDU SMARTZ` Modules
- **Sign-In & User Profile Drawer** (`24SP-038-SE` / `uitu2026`, plus 1-click demo login)
- **Dashboard:** `My Stats` (Current Balance, CGPA, Registered Courses, Average Attendance), `My Courses` (with ELMS Topic drill-down buttons), `My Overview`, `My Activity` vertical timeline, `My GPA` SVG sparkline, `My Marked Attendance`, `Announcements`, `Todo List`, `Degree Completion` teal radial donut gauge, and `Financial Ledger`.
- **Sidebar Modules:** `Course` (authentic `ACCESS RESTRICTED` native `<dialog>`), `ELMS Topics` (amber `Material`, `Assignment`, `Announcement`, `Exam`, `Online Class`), `Attendance`, `Time Table`, `Assessment Result` (with Session/Course filters), `Exam Seating Plan`, `Student Unofficial Transcript`, `Print Admit Card`, `My General Ledger`, `Fee Challan`, `Road Map`, `PLO Attainment`, and `Todo List`.

## Added Desired Features
1. **75% Attendance Safe-Margin Calculator:** Computes exact safe skips (`>= 75%`) or consecutive classes required to recover above `75%` per course, with a clickable eye-icon `<dialog>` simulator to test attending/missing future sessions.
2. **Smart Chronological Weekly Timetable (with Classic Toggle):** Fixes the real portal's alphabetical weekday column quirk (`Friday, Monday, Saturday, Sunday, Thursday, Tuesday, Wednesday`) with a chronological Mon–Sat visual card grid while keeping a 1-click toggle to compare against the Classic table.
3. **Interactive "What-If" CGPA Simulator (`POST /api/portal/simulate-gpa`):** Live Fall 2026 SGPA and cumulative CGPA projection with presets (`Target 4.0`, `Current Estimate`, `Safe B Plan`).
4. **CSE-301 Lab Submission Tracker & Live Todo CRUD (`PATCH /api/portal/labs/{id}`, `POST/DELETE /api/portal/todos`):** Live submission checklist for Labs 1–11 and real-time Todo tasks synced with the Dashboard widget.
5. **Native `color-scheme` Dark Mode & Unified Responsive Shell:** Seamless System/Light/Dark mode using `<meta name="color-scheme">` and CSS `light-dark()` without FOUC, unified layout for `PLO Attainment`, and print styles for Transcript/Admit Card/Challan.

## Running & Testing

```bash
# Run portal locally (default http://127.0.0.1:8010)
"temu-clone/.venv/bin/python" "MY SDC LABS/lab 10/app.py"

# Run automated FastAPI TestClient unit tests
"temu-clone/.venv/bin/python" -m unittest discover -s "MY SDC LABS/lab 10" -v
```
