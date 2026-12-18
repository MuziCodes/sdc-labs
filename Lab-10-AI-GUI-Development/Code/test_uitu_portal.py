"""Unit and API tests for the CSE-301 Lab 10 UITU eDU SMARTZ Portal."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
from types import ModuleType
import unittest

from fastapi.testclient import TestClient


def _load_portal_module() -> ModuleType:
    """Load lab 10/app.py reliably regardless of current working directory."""
    app_path = Path(__file__).resolve().parent / "app.py"
    spec = importlib.util.spec_from_file_location("lab10_app", app_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load portal app from {app_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["lab10_app"] = module
    spec.loader.exec_module(module)
    return module


_PORTAL_MOD = _load_portal_module()


class TestUituStudentPortal(unittest.TestCase):
    """Verify UITU eDU SMARTZ Portal endpoints, static assets & features."""

    def setUp(self) -> None:
        """Create an isolated TestClient for each test case."""
        app = _PORTAL_MOD.create_app()
        self.client = TestClient(app)

    def test_root_and_static_assets_served(self) -> None:
        """Verify / serves eDU SMARTZ HTML and static assets offline."""
        root_res = self.client.get("/")
        self.assertEqual(root_res.status_code, 200)
        self.assertIn("text/html", root_res.headers["content-type"])
        self.assertIn("eDU SMARTZ", root_res.text)
        self.assertIn("UIT University", root_res.text)

        css_res = self.client.get("/static/styles.css")
        self.assertEqual(css_res.status_code, 200)
        self.assertIn("#3699ff", css_res.text)
        self.assertIn("light-dark(", css_res.text)

        js_res = self.client.get("/static/app.js")
        self.assertEqual(js_res.status_code, 200)
        self.assertIn("simulate-gpa", js_res.text)

        svg_res = self.client.get("/static/crest.svg")
        self.assertEqual(svg_res.status_code, 200)
        self.assertIn("UIT", svg_res.text)

    def test_health_endpoint(self) -> None:
        """Verify /api/health returns service readiness metadata."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["service"], "UITU Student Portal")
        self.assertEqual(body["theme"], "eDU SMARTZ")

    def test_auth_login_valid_and_invalid(self) -> None:
        """Verify demo login succeeds and bad credentials return 401."""
        ok_res = self.client.post(
            "/api/auth/login",
            json={"student_id": "24SP-038-SE", "password": "uitu2026"},
        )
        self.assertEqual(ok_res.status_code, 200)
        data = ok_res.json()
        self.assertTrue(data["authenticated"])
        self.assertEqual(data["student"]["name"], "Muzammil Ahmed")
        self.assertEqual(data["student"]["student_id"], "24sp-038-se")

        bad_res = self.client.post(
            "/api/auth/login",
            json={"student_id": "24sp-038-se", "password": "wrongpass"},
        )
        self.assertEqual(bad_res.status_code, 401)

    def test_overview_courses_and_attendance_margin_calculator(self) -> None:
        """Verify My Stats KPIs, <75% alert, and 75% safe-margin math."""
        overview_res = self.client.get("/api/portal/overview")
        self.assertEqual(overview_res.status_code, 200)
        overview = overview_res.json()
        self.assertEqual(overview["student"]["student_id"], "24sp-038-se")
        self.assertEqual(overview["kpis"]["low_attendance_count"], 1)
        self.assertEqual(overview["kpis"]["registered_courses"], 6)

        courses_res = self.client.get("/api/portal/courses")
        self.assertEqual(courses_res.status_code, 200)
        courses = courses_res.json()["courses"]
        by_code = {c["code"]: c for c in courses}

        # CSE-301: 22/24 = 91.7% -> eligible, can skip 5 classes (22/29=75.8%)
        self.assertIn("CSE-301", by_code)
        self.assertFalse(by_code["CSE-301"]["low_attendance"])
        self.assertEqual(by_code["CSE-301"]["safe_skips"], 5)
        self.assertEqual(by_code["CSE-301"]["classes_needed_for_75"], 0)

        # CSC-302: 25/35 = 71.4% -> warning, must attend next 5 (30/40=75.0%)
        self.assertIn("CSC-302", by_code)
        self.assertTrue(by_code["CSC-302"]["low_attendance"])
        self.assertEqual(by_code["CSC-302"]["safe_skips"], 0)
        self.assertEqual(by_code["CSC-302"]["classes_needed_for_75"], 5)

    def test_elms_assessments_seating_roadmap_and_fees(self) -> None:
        """Verify all replicated eDU SMARTZ sub-page API endpoints."""
        elms_res = self.client.get("/api/portal/elms/CSE-301")
        self.assertEqual(elms_res.status_code, 200)
        self.assertGreaterEqual(len(elms_res.json()["topics"]), 2)

        missing_elms = self.client.get("/api/portal/elms/UNKNOWN-999")
        self.assertEqual(missing_elms.status_code, 404)

        tt_res = self.client.get("/api/portal/timetable")
        self.assertEqual(tt_res.status_code, 200)
        self.assertGreaterEqual(len(tt_res.json()["slots"]), 8)

        assess_res = self.client.get("/api/portal/assessments")
        self.assertEqual(assess_res.status_code, 200)
        self.assertGreaterEqual(len(assess_res.json()["records"]), 5)

        seating_res = self.client.get("/api/portal/seating")
        self.assertEqual(seating_res.status_code, 200)
        self.assertGreaterEqual(len(seating_res.json()["seating"]), 5)

        road_res = self.client.get("/api/portal/roadmap")
        self.assertEqual(road_res.status_code, 200)
        self.assertGreaterEqual(len(road_res.json()["categories"]), 3)
        self.assertGreaterEqual(len(road_res.json()["plo_rows"]), 4)

        fee_res = self.client.get("/api/portal/fees")
        self.assertEqual(fee_res.status_code, 200)
        self.assertEqual(
            fee_res.json()["current_challan"]["challan_no"],
            "UITU-2026-84102",
        )

        tr_res = self.client.get("/api/portal/transcript")
        self.assertEqual(tr_res.status_code, 200)
        self.assertEqual(tr_res.json()["earned_credits"], 68)
        self.assertGreaterEqual(len(tr_res.json()["semesters"]), 4)

    def test_simulate_gpa_valid_and_invalid(self) -> None:
        """Verify What-If CGPA simulator math and invalid input rejection."""
        all_a = self.client.post(
            "/api/portal/simulate-gpa",
            json={
                "grades": {
                    "CSE-301": "A",
                    "CSE-301P": "A",
                    "CSC-315": "A",
                    "CNS-302": "A",
                    "CSC-302": "A",
                    "MGT-201": "A",
                }
            },
        )
        self.assertEqual(all_a.status_code, 200)
        body = all_a.json()
        self.assertEqual(body["projected_sgpa"], 4.0)
        self.assertEqual(body["projected_cgpa"], 3.63)
        self.assertEqual(body["delta_cgpa"], 0.09)

        bad_grade = self.client.post(
            "/api/portal/simulate-gpa",
            json={"grades": {"CSE-301": "Z+"}},
        )
        self.assertEqual(bad_grade.status_code, 422)

        unknown_course = self.client.post(
            "/api/portal/simulate-gpa",
            json={"grades": {"XYZ-999": "A"}},
        )
        self.assertEqual(unknown_course.status_code, 400)

    def test_labs_tracker_and_todo_crud(self) -> None:
        """Verify CSE-301 Lab Tracker PATCH and Todo List POST/DELETE."""
        list_res = self.client.get("/api/portal/labs")
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(list_res.json()["total_count"], 11)
        self.assertEqual(list_res.json()["completed_count"], 9)

        patch_res = self.client.patch(
            "/api/portal/labs/10",
            json={"status": "Completed", "notes": "eDU SMARTZ verified"},
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()["completed_count"], 10)

        missing_res = self.client.patch(
            "/api/portal/labs/99",
            json={"status": "Completed"},
        )
        self.assertEqual(missing_res.status_code, 404)

        create_todo = self.client.post(
            "/api/portal/todos",
            json={
                "task": "Review Final Exam Seating Plan",
                "due_date": "27-Dec-2026",
                "active": True,
                "status": "Pending",
                "priority": "High",
            },
        )
        self.assertEqual(create_todo.status_code, 201)
        todo_id = create_todo.json()["todo"]["todo_id"]

        del_todo = self.client.delete(f"/api/portal/todos/{todo_id}")
        self.assertEqual(del_todo.status_code, 200)

        del_missing = self.client.delete("/api/portal/todos/9999")
        self.assertEqual(del_missing.status_code, 404)


if __name__ == "__main__":
    unittest.main()
