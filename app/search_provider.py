from urllib.parse import urlparse
import httpx
from app.config import get_settings

class SearchProviderError(RuntimeError):
    pass

class SearXNGProvider:
    def __init__(self):
        self.base_url = get_settings().search_base_url
        self.language = get_settings().search_language

    async def search(self, query: str, limit: int = 10) -> list[dict]:
        if not self.base_url:
            raise SearchProviderError("search_provider_not_configured")
        parsed = urlparse(self.base_url)
        if parsed.scheme not in {"https", "http"} or not parsed.netloc:
            raise SearchProviderError("search_provider_url_invalid")
        if parsed.scheme != "https" and parsed.hostname not in {"localhost", "127.0.0.1", "searxng"}:
            raise SearchProviderError("search_provider_requires_https")
        async with httpx.AsyncClient(timeout=httpx.Timeout(15.0), follow_redirects=False) as client:
            response = await client.get(self.base_url, params={
                "q": query[:500], "format": "json", "language": self.language,
                "safesearch": 1, "pageno": 1,
            }, headers={"Accept": "application/json"})
        if response.status_code != 200:
            raise SearchProviderError(f"search_provider_http_{response.status_code}")
        try:
            payload = response.json()
        except ValueError as exc:
            raise SearchProviderError("search_provider_invalid_json") from exc
        output = []
        seen = set()
        for item in payload.get("results", []):
            url = item.get("url", "")
            parsed_result = urlparse(url)
            if parsed_result.scheme != "https" or not parsed_result.netloc or parsed_result.username or parsed_result.password:
                continue
            canonical = f"https://{parsed_result.netloc.lower()}{parsed_result.path.rstrip('/')}"
            if canonical in seen:
                continue
            seen.add(canonical)
            output.append({
                "url": url, "canonical_url": canonical,
                "title": (item.get("title") or "")[:500],
                "content": (item.get("content") or "")[:2000],
                "publisher": parsed_result.netloc[:255],
            })
            if len(output) >= min(max(limit, 1), 20):
                break
        return output
