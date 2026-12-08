"""Configuration loader for Parliament DistillMine."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    delphi_api_key: str
    delphi_base_url: str
    delphi_markets_url: str
    delphi_wallet_address: str
    agent_id: str
    agent_harness: str
    agent_model: str
    llm_api_key: str
    llm_base_url: str
    llm_model: str
    tavily_api_key: str
    firecrawl_api_key: str
    sqlite_db_path: Path
    artifacts_dir: Path
    skills_dir: Path
    default_dry_run: bool


def load_settings() -> Settings:
    root = Path(os.getenv("PARLIAMENT_ROOT", ".")).resolve()
    delphi_key = os.getenv("DELPHI_API_ACCESS_KEY") or os.getenv("DELPHI_API_KEY", "")
    return Settings(
        delphi_api_key=delphi_key,
        delphi_base_url=os.getenv("DELPHI_BASE_URL", "https://delphi.fyi").rstrip("/"),
        delphi_markets_url=os.getenv(
            "DELPHI_MARKETS_URL", "https://competition.delphi.fyi/markets.json"
        ),
        delphi_wallet_address=os.getenv("DELPHI_WALLET_ADDRESS", ""),
        agent_id=os.getenv("AGENT_ID", "krmaazha-distillmine-v1"),
        agent_harness=os.getenv("AGENT_HARNESS", "parliament-distillmine"),
        agent_model=os.getenv("AGENT_MODEL", "gpt-4o-mini"),
        llm_api_key=os.getenv("LLM_API_KEY", os.getenv("OPENAI_API_KEY", "")),
        llm_base_url=os.getenv("LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
        llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
        tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
        firecrawl_api_key=os.getenv("FIRECRAWL_API_KEY", ""),
        sqlite_db_path=root / os.getenv("SQLITE_DB_PATH", "data/parliament_memory.db"),
        artifacts_dir=root / os.getenv("ARTIFACTS_DIR", "artifacts"),
        skills_dir=root / "skills",
        default_dry_run=os.getenv("DEFAULT_DRY_RUN", "true").lower() in ("1", "true", "yes"),
    )
