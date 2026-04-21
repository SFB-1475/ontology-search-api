from .base import SearchDocument
from ..gitlab_issues import load_gitlab_issues
from ..settings import get_gitlab_issues_settings


class GitLabIssuesSource:
    """Convert cached GitLab issues into normalized search documents."""

    source_name = "gitlab_issues"

    def __init__(self, cfg=None):
        self.settings = get_gitlab_issues_settings(cfg)

    def _field_text(self, issue, field):
        value = issue.get(field)
        if value is None:
            return ""
        if isinstance(value, list):
            return " ".join(str(item) for item in value)
        return str(value)

    def _build_search_text(self, issue):
        return ". ".join(
            text for text in (self._field_text(issue, field) for field in self.settings["search_fields"]) if text
        )

    def _build_return_fields(self, issue):
        fields = {}
        for field in self.settings["return_fields"]:
            fields[field] = issue.get(field, [] if field in {"labels", "notes"} else "")
        return fields

    def documents(self) -> list[SearchDocument]:
        documents = []
        for issue in load_gitlab_issues(self.settings):
            project = issue.get("project", "")
            iid = issue.get("iid", "")
            doc_id = f"{self.source_name}:{project}:{iid}"
            fields = self._build_return_fields(issue)
            documents.append(
                SearchDocument(
                    id=doc_id,
                    source=self.source_name,
                    search_text=self._build_search_text(issue),
                    fields=fields,
                    url=issue.get("url") or fields.get("url"),
                )
            )
        return documents
