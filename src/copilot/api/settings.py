"""Day 13 Lab 4: the API's settings, read once from .env (through copilot.config).

Routes never read os.environ themselves: they ask for Settings with Depends(get_settings).
In a test you can hand the app different settings (app.dependency_overrides[get_settings] = ...).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from .. import config


@dataclass(frozen=True)
class Settings:
    title: str
    max_page: int  # the largest ?limit= a client may ask for
    log_level: str
    embed_offline: bool


@lru_cache  # build it once; every request gets the same object
def get_settings() -> Settings:
    return Settings(
        title=config.API_TITLE,
        max_page=config.API_MAX_PAGE,
        log_level=config.LOG_LEVEL,
        embed_offline=config.EMBED_OFFLINE,
    )
