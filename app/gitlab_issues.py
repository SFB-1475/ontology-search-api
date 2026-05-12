import json
import os
from pathlib import Path
from urllib.parse import quote

import requests

from .paths import DATA_DIR
from .settings import get_config, get_gitlab_issues_settings


def gitlab_issues_cache_path(settings=None):
    settings = settings or get_gitlab_issues_settings()
    cache_file = Path(settings["cache_file"])
    if not cache_file.is_absolute():
        cache_file = DATA_DIR / cache_file
    return cache_file


def issue_matches_labels(issue, include_labels, exclude_labels, label_match):
    labels = set(issue.get("labels") or [])
    include = set(include_labels or [])
    exclude = set(exclude_labels or [])

    if exclude and labels.intersection(exclude):
        return False
    if not include:
        return True
    if label_match == "all":
        return include.issubset(labels)
    return bool(labels.intersection(include))


class GitLabIssuesClient:
    def __init__(self, base_url, token=None, timeout=30):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        if token:
            self.session.headers.update({"PRIVATE-TOKEN": token})

    def _get_paginated(self, path, params=None):
        url = f"{self.base_url}/api/v4{path}"
        page = 1
        results = []
        while True:
            page_params = dict(params or {})
            page_params.update({"page": page, "per_page": 100})
            response = self.session.get(url, params=page_params, timeout=self.timeout)
            response.raise_for_status()
            results.extend(response.json())

            next_page = response.headers.get("X-Next-Page")
            if not next_page:
                break
            page = int(next_page)

        return results

    def fetch_project_issues(self, project, states):
        encoded_project = quote(project, safe="")
        state_values = states or ["opened"]
        if "all" in state_values:
            state_values = ["all"]

        issues = []
        seen = set()
        for state in state_values:
            params = {"state": state}
            for issue in self._get_paginated(f"/projects/{encoded_project}/issues", params=params):
                key = issue.get("id") or issue.get("iid")
                if key in seen:
                    continue
                seen.add(key)
                issues.append(issue)

        return issues

    def fetch_issue_notes(self, project, issue_iid):
        encoded_project = quote(project, safe="")
        notes = self._get_paginated(f"/projects/{encoded_project}/issues/{issue_iid}/notes")
        return [note.get("body", "") for note in notes if not note.get("system") and note.get("body")]


def normalize_issue(project, issue, notes=None):
    author = issue.get("author") or {}
    return {
        "project": project,
        "id": issue.get("id"),
        "iid": issue.get("iid"),
        "title": issue.get("title") or "",
        "description": issue.get("description") or "",
        "state": issue.get("state") or "",
        "labels": issue.get("labels") or [],
        "author": author.get("username") or author.get("name") or "",
        "created_at": issue.get("created_at") or "",
        "updated_at": issue.get("updated_at") or "",
        "url": issue.get("web_url") or "",
        "notes": notes or [],
    }


def fetch_gitlab_issues(settings=None):
    settings = settings or get_gitlab_issues_settings()
    if not settings["projects"]:
        raise ValueError("No GitLab projects configured in [gitlab_issues] projects")
    if settings["label_match"] not in {"any", "all"}:
        raise ValueError("[gitlab_issues] label_match must be one of: any, all")

    token = os.getenv(settings["token_env"])
    client = GitLabIssuesClient(settings["base_url"], token=token)
    needs_notes = "notes" in set(settings["search_fields"] + settings["return_fields"])

    issues = []
    for project in settings["projects"]:
        for issue in client.fetch_project_issues(project, settings["states"]):
            normalized = normalize_issue(project, issue)
            if not issue_matches_labels(
                normalized,
                settings["include_labels"],
                settings["exclude_labels"],
                settings["label_match"],
            ):
                continue

            if needs_notes:
                normalized["notes"] = client.fetch_issue_notes(project, issue["iid"])

            issues.append(normalized)

    return issues


def save_gitlab_issues(issues, settings=None):
    path = gitlab_issues_cache_path(settings)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump({"issues": issues}, f, ensure_ascii=False, indent=2)
    return path


def load_gitlab_issues(settings=None):
    path = gitlab_issues_cache_path(settings)
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)
    if isinstance(payload, list):
        return payload
    return payload.get("issues", [])


def sync_gitlab_issues(cfg=None):
    settings = get_gitlab_issues_settings(cfg or get_config())
    issues = fetch_gitlab_issues(settings)
    path = save_gitlab_issues(issues, settings)
    return path, len(issues)
