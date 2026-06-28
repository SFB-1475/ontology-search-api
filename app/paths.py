import configparser
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]  # one level above app/
DEFAULT_CONFIG_PATH = ROOT_DIR / "config.ini"


def _load_path_overrides(config_path: Path) -> dict[str, str]:
    cfg = configparser.ConfigParser()
    cfg.optionxform = str
    if not cfg.read(config_path, encoding="utf-8") or not cfg.has_section("paths"):
        return {}
    return {key: value.strip() for key, value in cfg.items("paths") if value.strip()}


_PATH_OVERRIDES = _load_path_overrides(DEFAULT_CONFIG_PATH)

def env_path(name: str, default: Path) -> Path:
    v = os.getenv(name)
    return Path(v).expanduser().resolve() if v else default

def config_path(name: str, default: Path) -> Path:
    raw = _PATH_OVERRIDES.get(name)
    if not raw:
        return default
    candidate = Path(raw).expanduser()
    if not candidate.is_absolute():
        candidate = ROOT_DIR / candidate
    return candidate.resolve()


CONFIG_PATH = env_path("CONFIG_PATH", DEFAULT_CONFIG_PATH)
DATA_DIR = env_path("DATA_DIR", config_path("data_dir", ROOT_DIR / "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

ONTOLOGY_PATH = env_path("ONTOLOGY_PATH", DATA_DIR / config_path("ontology", Path("ontology.ttl")).name)
SYNONYMS_PATH = env_path("SYNONYMS_PATH", DATA_DIR / config_path("synonyms_csv", Path("synonyms.csv")).name)
DB_PATH = env_path("DB_PATH", DATA_DIR / config_path("db", Path("data.db")).name)
GITLAB_ISSUES_PATH = env_path(
    "GITLAB_ISSUES_PATH",
    DATA_DIR / config_path("cache_file", Path("gitlab_issues.json")).name,
)
