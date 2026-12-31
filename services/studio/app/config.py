import os
from pathlib import Path

from sqlalchemy import URL, create_engine

ROOT = Path(__file__).resolve().parents[3]
DATA = Path(os.getenv("ARTIFACT_ROOT", ROOT / "data")).resolve()
PROJECT = "00000000-0000-4000-8000-000000000001"
PROVIDER = os.getenv("AI_PROVIDER", "fixture")
BROKER = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
ORIGIN = os.getenv("WEB_ORIGIN", "http://127.0.0.1:3100")
CLI_PROVIDERS = {"codex_cli": "codex", "antigravity_cli": "agy"}
CLI_RESEARCH_MODES = ("curated", "gemini", "antigravity_search", "codex_search")
CLI_RESEARCH = os.getenv("AI_CLI_RESEARCH", "curated")
MODELS = [os.getenv("GEMINI_" + k + "_MODEL", "") for k in ("RESEARCH", "WRITER")]
if PROVIDER in CLI_PROVIDERS:
    MODELS = [
        MODELS[0] if CLI_RESEARCH == "gemini" else CLI_RESEARCH,
        os.getenv("AI_CLI_MODEL") or "default",
    ]


def evidence_origin(config: dict) -> str:
    name = config["provider"]
    if name in CLI_PROVIDERS and config["models"][0] == "curated":
        return "curated"
    return "fixture" if name == "fixture" else "live"


DB_URL = URL.create(
    "mysql+pymysql",
    username=os.getenv("MYSQL_USER", "wildlife"),
    password=os.getenv("MYSQL_PASSWORD"),
    host=os.getenv("MYSQL_HOST", "mysql"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    database=os.getenv("MYSQL_DATABASE", "wildlife"),
    query={"charset": "utf8mb4"},
)
engine = create_engine(
    DB_URL,
    pool_pre_ping=True,
    pool_recycle=900,
    isolation_level="READ COMMITTED",
    hide_parameters=True,
    connect_args={"init_command": "SET time_zone='+00:00'", "connect_timeout": 4},
)
