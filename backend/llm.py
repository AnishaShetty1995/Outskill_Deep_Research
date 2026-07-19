from .config import get_config


class FallbackLLM:
    def invoke(self, prompt):
        return type("Message", (), {"content": "LLM not configured. Set OPENROUTER_API_KEY and rerun."})()


def get_llm(model=None, temperature=None):
    """Create an LLM client; fall back gracefully when credentials are missing."""
    config = get_config()
    if not config.openrouter_api_key:
        return FallbackLLM()

    try:
        from langchain_openai import ChatOpenAI
    except Exception:  # pragma: no cover - dependency may be missing
        return FallbackLLM()

    return ChatOpenAI(
        model=model or config.planner_model,
        api_key=config.openrouter_api_key,
        base_url=config.openrouter_base_url,
        temperature=temperature if temperature is not None else config.default_temp,
        max_tokens=config.max_tokens,
    )
