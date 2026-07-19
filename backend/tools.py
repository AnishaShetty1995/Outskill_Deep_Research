from .config import get_config


class TavilySearch:
    """Minimal web search wrapper."""

    def __init__(self):
        self.client = None
        config = get_config()
        if config.tavily_api_key:
            try:
                from tavily import TavilyClient

                self.client = TavilyClient(api_key=config.tavily_api_key)
            except Exception:  # pragma: no cover - dependency may be missing
                self.client = None

    def search(self, query, max_results=5):
        if self.client is None:
            return [{"title": "Tavily not configured", "content": "Set TAVILY_API_KEY to enable web search."}]

        return self.client.search(
            query=query,
            max_results=max_results,
            search_depth="advanced",
            include_answer=True,
            include_raw_content=True,
        )
