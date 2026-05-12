from .gitlab_issues_source import GitLabIssuesSource
from .skos_source import SkosSource
from ..settings import get_enabled_sources


def build_sources(ontology, cfg):
    sources = []
    for source_name in get_enabled_sources(cfg):
        if source_name == "skos":
            sources.append(SkosSource(ontology))
        elif source_name == "gitlab_issues":
            sources.append(GitLabIssuesSource(cfg))
        else:
            raise ValueError(f"Unknown source in config: {source_name}")
    return sources
