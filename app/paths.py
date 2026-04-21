# paths.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = Path(__file__).resolve().parents[1]  # one level above app/

def env_path(name: str, default: Path) -> Path:
    v = os.getenv(name)
    return Path(v).expanduser().resolve() if v else default

DATA_DIR = env_path("DATA_DIR", ROOT_DIR / "data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

CONFIG_PATH   = env_path("CONFIG_PATH",   ROOT_DIR / "config.ini")
ONTOLOGY_PATH = env_path("ONTOLOGY_PATH", DATA_DIR / "ontology.ttl")
SYNONYMS_PATH = env_path("SYNONYMS_PATH", DATA_DIR / "synonyms.csv")
DB_PATH       = env_path("DB_PATH",       DATA_DIR / "data.db")
GITLAB_ISSUES_PATH = env_path("GITLAB_ISSUES_PATH", DATA_DIR / "gitlab_issues.json")
