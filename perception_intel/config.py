from __future__ import annotations
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///perception_intel.db")
    serper_api_key: str = os.getenv("SERPER_API_KEY", "")
    time_bucket_seconds: int = int(os.getenv("PIPELINE_TIME_BUCKET_SECONDS", "3600"))
    lookback_days: int = int(os.getenv("PIPELINE_LOOKBACK_DAYS", "30"))

settings = Settings()
