from .config import get_config
import json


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
            return [{"title": "Tavily not configured", "url": "", "content": "Set TAVILY_API_KEY to enable web search."}]

        try:
            results = self.client.search(
                query=query,
                max_results=max_results,
                search_depth="advanced",
                include_answer=True,
                include_raw_content=True,
            )
            
            # Clean and normalize results
            cleaned_results = []
            if isinstance(results, dict) and "results" in results:
                results = results["results"]
            
            for result in results:
                cleaned = self._clean_result(result)
                if cleaned:
                    cleaned_results.append(cleaned)
            
            return cleaned_results if cleaned_results else [{"title": "No results found", "url": "", "content": ""}]
        except Exception as e:
            return [{"title": f"Search error: {str(e)[:50]}", "url": "", "content": ""}]
    
    @staticmethod
    def _clean_result(result):
        """Convert Tavily result to clean dict with string values."""
        try:
            # Handle dict-like results
            if isinstance(result, dict):
                return {
                    "title": str(result.get("title", "Untitled")).strip() or "Untitled",
                    "url": str(result.get("url", "")).strip() or "",
                    "content": str(result.get("content", "") or result.get("raw_content", "")).strip() or "",
                }
            else:
                # Handle object-like results with attributes
                title = getattr(result, "title", None)
                url = getattr(result, "url", None)
                content = getattr(result, "content", None) or getattr(result, "raw_content", None)
                
                # Convert to strings and handle None values
                title_str = str(title).strip() if title and not callable(title) else "Untitled"
                url_str = str(url).strip() if url and not callable(url) else ""
                content_str = str(content).strip() if content and not callable(content) else ""
                
                # Skip if title looks like a method representation
                if "<" in title_str and "method" in title_str:
                    title_str = "Untitled"
                
                return {
                    "title": title_str or "Untitled",
                    "url": url_str or "",
                    "content": content_str or "",
                }
        except Exception:
            return None
