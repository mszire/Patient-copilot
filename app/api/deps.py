from functools import lru_cache

from app.agents.triage_agent import TriageAgent
from app.config import Settings, get_settings


@lru_cache(maxsize=1)
def get_agent() -> TriageAgent:
    return TriageAgent(get_settings())


def settings_dependency() -> Settings:
    return get_settings()
