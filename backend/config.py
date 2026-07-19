import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    def load_dotenv(*_args, **_kwargs):
        return False

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_FILE = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_FILE, override=True)


@dataclass(frozen=True)
class Config:
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_base_url: str = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

    planner_model: str = os.getenv("PLANNER_MODEL", "openai/gpt-4o-mini")
    retriever_model: str = os.getenv("RETRIEVER_MODEL", "openai/gpt-4o-mini")
    analyst_model: str = os.getenv("ANALYST_MODEL", "anthropic/claude-3.5-haiku")
    writer_model: str = os.getenv("WRITER_MODEL", "openai/gpt-4o")
    judge_model: str = os.getenv("JUDGE_MODEL", "openai/gpt-4o-mini")

    default_temp: float = float(os.getenv("DEFAULT_TEMPERATURE", "0.3"))
    judge_temp: float = float(os.getenv("JUDGE_TEMPERATURE", "0.0"))
    max_tokens: int = int(os.getenv("MAX_TOKENS", "4096"))

    tavily_api_key: str = os.getenv("TAVILY_API_KEY", "")
    langsmith_api_key: str = os.getenv("LANGSMITH_API_KEY", "")
    langsmith_project: str = os.getenv("LANGSMITH_PROJECT", "research-agent")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    @classmethod
    def from_env(cls):
        return cls()


def get_config():
    return Config.from_env()
