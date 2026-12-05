import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

from django.test import TestCase

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter
from . import views


class EntityTests(TestCase):
    def test_issue_priority_subclasses_override_description(self):
        critical = CriticalIssue(1, "Broken login", "", "open", "critical", 1)
        low = LowPriorityIssue(2, "Fix typo", "", "open", "low", 1)

        self.assertEqual(
            critical.describe(),
            "[URGENT] Broken login — needs immediate attention",
        )
        self.assertEqual(
            low.describe(),
            "Fix typo — low priority, handle when free",
        )
        self.assertEqual(Issue(3, "Task", "", "open", "high", 1).describe(), "Task [high]")

    def test_entity_validation_rejects_empty_or_invalid_values(self):
        with self.assertRaisesMessage(ValueError, "Name cannot be empty"):
            Reporter(1, " ", "person@example.com", "backend").validate()
        with self.assertRaisesMessage(ValueError, "Title cannot be empty"):
            Issue(1, " ", "", "open", "low", 1).validate()
        with self.assertRaisesMessage(ValueError, "Invalid status"):
            Issue(1, "Task", "", "queued", "low", 1).validate()


class ApiTests(TestCase):
    def setUp(self):
        self.temporary_directory = TemporaryDirectory()
        self.reporters_file = Path(self.temporary_directory.name) / "reporters.json"
        self.issues_file = Path(self.temporary_directory.name) / "issues.json"
        self.reporters_file.write_text("[]", encoding="utf-8")
        self.issues_file.write_text("[]", encoding="utf-8")
        self.files_patch = patch.multiple(
            views,
            REPORTERS_FILE=self.reporters_file,
            ISSUES_FILE=self.issues_file,
        )
        self.files_patch.start()
        self.addCleanup(self.files_patch.stop)
        self.addCleanup(self.temporary_directory.cleanup)

    def post_json(self, url, data):
        return self.client.post(
            url,
            data=json.dumps(data),
            content_type="application/json",
        )

    def test_create_reporter_and_issue_with_critical_description(self):
        reporter_response = self.post_json(
            "/api/reporters/",
            {
                "name": "Ada Lovelace",
                "email": "ada@example.com",
                "team": "backend",
            },
        )
        self.assertEqual(reporter_response.status_code, 201)
        self.assertEqual(reporter_response.json()["id"], 1)

        issue_response = self.post_json(
            "/api/issues/",
            {
                "title": "Login button not working",
                "description": "Users cannot sign in",
                "status": "open",
                "priority": "critical",
                "reporter_id": 1,
            },
        )
        self.assertEqual(issue_response.status_code, 201)
        self.assertEqual(
            issue_response.json()["message"],
            "[URGENT] Login button not working — needs immediate attention",
        )
        self.assertNotIn("message", json.loads(self.issues_file.read_text(encoding="utf-8"))[0])

    def test_validation_failure_and_not_found(self):
        invalid_response = self.post_json(
            "/api/issues/",
            {
                "title": "",
                "description": "",
                "status": "open",
                "priority": "low",
                "reporter_id": 1,
            },
        )
        self.assertEqual(invalid_response.status_code, 400)
        self.assertEqual(invalid_response.json(), {"error": "Title cannot be empty"})

        missing_response = self.client.get("/api/issues/?id=1")
        self.assertEqual(missing_response.status_code, 404)
        self.assertEqual(missing_response.json(), {"error": "Issue not found"})

    def test_create_low_priority_issue_and_reject_invalid_priority(self):
        self.post_json(
            "/api/reporters/",
            {"name": "Ada", "email": "ada@example.com", "team": "backend"},
        )
        response = self.post_json(
            "/api/issues/",
            {
                "title": "Fix typo",
                "description": "",
                "status": "open",
                "priority": "low",
                "reporter_id": 1,
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["message"], "Fix typo — low priority, handle when free")

        invalid_response = self.post_json(
            "/api/issues/",
            {
                "title": "Invalid priority",
                "description": "",
                "status": "open",
                "priority": ["critical"],
                "reporter_id": 1,
            },
        )
        self.assertEqual(invalid_response.status_code, 400)
        self.assertEqual(invalid_response.json(), {"error": "Invalid priority"})

    def test_filter_issues_by_status(self):
        self.post_json(
            "/api/reporters/",
            {"name": "Ada", "email": "ada@example.com", "team": "backend"},
        )
        self.post_json(
            "/api/issues/",
            {
                "title": "Open task",
                "description": "",
                "status": "open",
                "priority": "medium",
                "reporter_id": 1,
            },
        )
        self.post_json(
            "/api/issues/",
            {
                "title": "Resolved task",
                "description": "",
                "status": "resolved",
                "priority": "high",
                "reporter_id": 1,
            },
        )

        response = self.client.get("/api/issues/?status=open")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["title"] for item in response.json()], ["Open task"])
