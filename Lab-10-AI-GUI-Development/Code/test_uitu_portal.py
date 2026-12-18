"""Unit and API tests for the CSE-301 Lab 10 UITU Student Portal."""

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
    """Verify UITU Student Portal endpoints, static assets, and validations."""

    def setUp(self) -> None:
        """Create an isolated TestClient for each test case."""
        app = _PORTAL_MOD.create_app()
        self.client = TestClient(app)

    def test_root_and_static_assets_served(self) -> None:
        """Verify / serves HTML and static CSS/JS files load offline."""
        root_res = self.client.get("/")
        self.assertEqual(root_res.status_code, 200)
        self.assertIn("text/html", root_res.headers["content-type"])
        self.assertIn("UIT University", root_res.text)

        css_res = self.client.get("/static/styles.css")
        self.assertEqual(css_res.status_code, 200)
        self.assertIn("--navy-900", css_res.text)

        js_res = self.client.get("/static/app.js")
        self.assertEqual(js_res.status_code, 200)
        self.assertIn("simulate-gpa", js_res.text)

    def test_health_endpoint(self) -> None:
        """Verify /api/health returns service readiness metadata."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["service"], "UITU Student Portal")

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

    def test_overview_courses_and_low_attendance_warning(self) -> None:
        """Verify overview KPIs and <75% attendance warning flag on SWE-302."""
        overview_res = self.client.get("/api/portal/overview")
        self.assertEqual(overview_res.status_code, 200)
        overview = overview_res.json()
        self.assertEqual(overview["student"]["student_id"], "24sp-038-se")
        self.assertEqual(overview["kpis"]["low_attendance_count"], 1)

        courses_res = self.client.get("/api/portal/courses")
        self.assertEqual(courses_res.status_code, 200)
        courses = courses_res.json()["courses"]
        by_code = {c["code"]: c for c in courses}
        self.assertIn("CSE-301", by_code)
        self.assertFalse(by_code["CSE-301"]["low_attendance"])
        self.assertIn("SWE-302", by_code)
        self.assertLess(by_code["SWE-302"]["attendance_pct"], 75.0)
        self.assertTrue(by_code["SWE-302"]["low_attendance"])

    def test_timetable_fees_and_transcript(self) -> None:
        """Verify timetable, fee ledger, and transcript endpoints."""
        tt_res = self.client.get("/api/portal/timetable")
        self.assertEqual(tt_res.status_code, 200)
        self.assertGreaterEqual(len(tt_res.json()["slots"]), 8)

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
                    "CSE-305": "A",
                    "SWE-302": "A",
                    "CSC-311": "A",
                    "MGT-204": "A",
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

    def test_labs_tracker_list_and_patch(self) -> None:
        """Verify CSE-301 Labs 1-11 list, status PATCH, and bounds checks."""
        list_res = self.client.get("/api/portal/labs")
        self.assertEqual(list_res.status_code, 200)
        list_data = list_res.json()
        self.assertEqual(list_data["total_count"], 11)
        self.assertEqual(list_data["completed_count"], 9)

        patch_res = self.client.patch(
            "/api/portal/labs/10",
            json={"status": "Completed", "notes": "Portal verified"},
        )
        self.assertEqual(patch_res.status_code, 200)
        patch_data = patch_res.json()
        self.assertEqual(patch_data["lab"]["status"], "Completed")
        self.assertEqual(patch_data["lab"]["notes"], "Portal verified")
        self.assertEqual(patch_data["completed_count"], 10)

        missing_res = self.client.patch(
            "/api/portal/labs/99",
            json={"status": "Completed"},
        )
        self.assertEqual(missing_res.status_code, 404)

        invalid_status = self.client.patch(
            "/api/portal/labs/10",
            json={"status": "InvalidState"},
        )
        self.assertEqual(invalid_status.status_code, 422)


if __name__ == "__main__":
    unittest.main()
