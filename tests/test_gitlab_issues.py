import json
import tempfile
import unittest
from pathlib import Path

from app import gitlab_issues


class GitLabIssuesTests(unittest.TestCase):
    def test_issue_matches_labels_with_any_mode(self):
        issue = {"labels": ["bug", "urgent"]}

        self.assertTrue(gitlab_issues.issue_matches_labels(issue, ["bug"], [], "any"))
        self.assertFalse(gitlab_issues.issue_matches_labels(issue, ["feature"], [], "any"))

    def test_issue_matches_labels_with_all_mode_and_exclusions(self):
        issue = {"labels": ["bug", "urgent", "backend"]}

        self.assertTrue(gitlab_issues.issue_matches_labels(issue, ["bug", "backend"], [], "all"))
        self.assertFalse(gitlab_issues.issue_matches_labels(issue, ["bug", "frontend"], [], "all"))
        self.assertFalse(gitlab_issues.issue_matches_labels(issue, [], ["urgent"], "all"))

    def test_normalize_issue_supplies_defaults(self):
        issue = {"id": 1, "iid": 2}

        self.assertEqual(
            gitlab_issues.normalize_issue("group/project", issue),
            {
                "project": "group/project",
                "id": 1,
                "iid": 2,
                "title": "",
                "description": "",
                "state": "",
                "labels": [],
                "author": "",
                "created_at": "",
                "updated_at": "",
                "url": "",
                "notes": [],
            },
        )

    def test_load_gitlab_issues_supports_wrapped_payload(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_path = Path(tmpdir) / "issues.json"
            cache_path.write_text(json.dumps({"issues": [{"id": 1}]}), encoding="utf-8")

            issues = gitlab_issues.load_gitlab_issues({"cache_file": str(cache_path)})

        self.assertEqual(issues, [{"id": 1}])

    def test_load_gitlab_issues_supports_legacy_list_payload(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cache_path = Path(tmpdir) / "issues.json"
            cache_path.write_text(json.dumps([{"id": 1}]), encoding="utf-8")

            issues = gitlab_issues.load_gitlab_issues({"cache_file": str(cache_path)})

        self.assertEqual(issues, [{"id": 1}])


if __name__ == "__main__":
    unittest.main()
