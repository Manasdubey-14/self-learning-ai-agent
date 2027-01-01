"""A small, key-free web-search tool backed by DuckDuckGo's HTML results."""

from html.parser import HTMLParser
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

import httpx


SEARCH_URL = "https://html.duckduckgo.com/html/"
DEFAULT_RESULT_LIMIT = 5


class _DuckDuckGoResultsParser(HTMLParser):
    """Extract titles, destinations, and snippets from DuckDuckGo's HTML page."""

    def __init__(self) -> None:
        super().__init__()
        self.results: list[dict[str, str]] = []
        self._result: dict[str, str] | None = None
        self._capture: str | None = None

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())

        if tag == "div" and "result" in classes:
            self._result = {"title": "", "url": "", "snippet": ""}
            return

        if self._result is None:
            return

        if "result__a" in classes:
            self._result["url"] = _destination_url(attributes.get("href") or "")
            self._capture = "title"
        elif "result__snippet" in classes:
            self._capture = "snippet"

    def handle_data(self, data: str) -> None:
        if self._result is not None and self._capture is not None:
            self._result[self._capture] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self._result is not None:
            self._finish_result()
        elif self._capture is not None and tag in {"a", "span", "div"}:
            self._capture = None

    def close(self) -> None:
        self._finish_result()
        super().close()

    def _finish_result(self) -> None:
        if self._result is None:
            return

        result = {
            key: " ".join(value.split())
            for key, value in self._result.items()
        }

        if result["title"] and result["url"]:
            self.results.append(result)

        self._result = None
        self._capture = None


def _destination_url(url: str) -> str:
    """Turn DuckDuckGo redirect URLs into their original destination."""
    if not url:
        return ""

    parsed = urlparse(url)
    redirect_target = parse_qs(parsed.query).get("uddg", [""])[0]
    return unquote(redirect_target) if redirect_target else url


def search_web(query: str, max_results: int = DEFAULT_RESULT_LIMIT) -> dict[str, Any]:
    """Search the web without requiring a paid API key.

    Only the fixed DuckDuckGo endpoint is requested; user input is passed as a
    search query rather than as a URL.
    """
    normalized_query = query.strip()

    if not normalized_query:
        return {"success": False, "error": "A search query is required."}

    if len(normalized_query) > 500:
        return {"success": False, "error": "Search query is too long."}

    try:
        result_limit = max(1, min(int(max_results), 10))
    except (TypeError, ValueError):
        result_limit = DEFAULT_RESULT_LIMIT

    try:
        response = httpx.get(
            SEARCH_URL,
            params={"q": normalized_query},
            headers={
                "Accept": "text/html,application/xhtml+xml",
                "User-Agent": "SelfLearningAIAgent/1.0 (+local educational project)",
            },
            timeout=10.0,
            follow_redirects=True,
        )
        response.raise_for_status()
    except httpx.HTTPError as error:
        return {
            "success": False,
            "query": normalized_query,
            "error": f"Web search request failed: {error}",
        }

    parser = _DuckDuckGoResultsParser()
    parser.feed(response.text)
    parser.close()

    results = parser.results[:result_limit]
    return {
        "success": True,
        "provider": "DuckDuckGo",
        "query": normalized_query,
        "results": results,
    }
