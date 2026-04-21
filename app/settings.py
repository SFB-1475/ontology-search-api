# settings.py
import configparser
import json
from pathlib import Path

from .paths import CONFIG_PATH


_CONFIG_CACHE = None


def get_config(config_path=CONFIG_PATH):
    """Read config.ini once and return a cached ConfigParser."""
    global _CONFIG_CACHE
    if _CONFIG_CACHE is not None:
        return _CONFIG_CACHE

    cfg = configparser.ConfigParser()
    # Preserve case (prefLabel stays prefLabel)
    cfg.optionxform = str

    config_path = Path(config_path)
    read_ok = cfg.read(config_path, encoding="utf-8")
    if not read_ok:
        raise FileNotFoundError(f"Could not read config file at: {config_path}")

    _CONFIG_CACHE = cfg
    return cfg


def split_csv(value):
    if not value:
        return []
    return [x.strip() for x in str(value).split(",") if x.strip()]


def parse_fallback_value(raw):
    """Parse JSON-ish values for fallbacks ("[]", "null", "true", "123")."""
    s = (raw or "").strip()
    if s == "":
        return ""
    try:
        return json.loads(s)
    except Exception:
        return raw


def get_str(section, key, fallback=None, cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section(section):
        return fallback
    return cfg.get(section, key, fallback=fallback)


def get_int(section, key, fallback=0, cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section(section):
        return fallback
    return cfg.getint(section, key, fallback=fallback)


def get_bool(section, key, fallback=False, cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section(section):
        return fallback
    return cfg.getboolean(section, key, fallback=fallback)


def get_list(section, key, fallback="", cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section(section):
        return split_csv(fallback)
    raw = cfg.get(section, key, fallback=fallback)
    return split_csv(raw)


def get_app_settings(cfg=None):
    """Read [app] settings. Returns a dict."""
    cfg = cfg or get_config()
    return {
        "return_url": get_bool("app", "return_url", True, cfg),
        "default_top_k": get_int("app", "default_top_k", 5, cfg),
        "max_top_k": get_int("app", "max_top_k", 50, cfg),
        "default_use_separate_synonyms": get_bool("app", "default_use_separate_synonyms", True, cfg),
        "max_query_length": get_int("app", "max_query_length", 256, cfg),
    }


def get_model_settings(cfg=None):
    """Read [models] settings. Returns a dict."""
    cfg = cfg or get_config()
    default_model = get_str("models", "default", "msmarco-MiniLM-L-12-v3", cfg)
    allowed = get_list("models", "allowed", "", cfg)  # empty => no whitelist
    return {"default": default_model, "allowed": allowed}


def get_enabled_sources(cfg=None):
    cfg = cfg or get_config()
    return get_list("sources", "enabled", "skos", cfg)


def get_search_fields(cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section("fields"):
        raise ValueError("Config error: missing [fields] section")
    fields = get_list("fields", "search", "", cfg)
    if not fields:
        raise ValueError("Config error: [fields] search must contain at least one field")
    return fields


def get_return_fields(cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section("fields"):
        raise ValueError("Config error: missing [fields] section")
    fields = get_list("fields", "return", "", cfg)
    if not fields:
        raise ValueError("Config error: [fields] return must contain at least one field")
    return fields


def get_gitlab_issues_settings(cfg=None):
    """Read [gitlab_issues] settings. Returns a dict."""
    cfg = cfg or get_config()
    return {
        "base_url": get_str("gitlab_issues", "base_url", "https://gitlab.com", cfg).rstrip("/"),
        "token_env": get_str("gitlab_issues", "token_env", "GITLAB_TOKEN", cfg),
        "projects": get_list("gitlab_issues", "projects", "", cfg),
        "states": get_list("gitlab_issues", "states", "opened", cfg),
        "include_labels": get_list("gitlab_issues", "include_labels", "", cfg),
        "exclude_labels": get_list("gitlab_issues", "exclude_labels", "", cfg),
        "label_match": get_str("gitlab_issues", "label_match", "any", cfg).lower(),
        "search_fields": get_list("gitlab_issues", "search_fields", "title, description, labels", cfg),
        "return_fields": get_list(
            "gitlab_issues",
            "return_fields",
            "project, iid, title, state, labels, author, created_at, updated_at, url",
            cfg,
        ),
        "cache_file": get_str("gitlab_issues", "cache_file", "gitlab_issues.json", cfg),
    }


def get_fallbacks(cfg=None):
    cfg = cfg or get_config()
    if not cfg.has_section("fallbacks"):
        return {}
    out = {}
    for key, raw in cfg.items("fallbacks"):
        out[key] = parse_fallback_value(raw)
    return out


def get_expand_settings(cfg=None):
    """Read [expand] section."""
    cfg = cfg or get_config()
    relations = get_list("expand", "relations", "", cfg)
    specs = {}
    for rel in relations:
        specs[rel] = {
            "fields": get_list("expand", f"{rel}_fields", "", cfg),
            "max_items": get_int("expand", f"{rel}_max_items", 5, cfg),
            "max_depth": get_int("expand", f"{rel}_max_depth", 1, cfg),
        }
    return {"relations": relations, "specs": specs}
