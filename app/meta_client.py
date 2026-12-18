import httpx
from app.config import get_settings

class MetaAPIError(RuntimeError):
    pass

class MetaTransportError(RuntimeError):
    pass

class MetaGraphClient:
    """Server-side Graph API client. Never logs or exposes access tokens."""
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = f"https://graph.facebook.com/{get_settings().meta_graph_version}"

    async def get(self, path: str, params: dict | None = None) -> dict:
        return await self._request("GET", path, params or {})

    async def post(self, path: str, data: dict) -> dict:
        return await self._request("POST", path, data)

    async def _request(self, method: str, path: str, values: dict) -> dict:
        if path.startswith("/") or ".." in path:
            raise ValueError("Graph API path must be a relative object/edge path")
        payload = dict(values)
        payload["access_token"] = self.access_token
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
                response = await client.request(method, f"{self.base_url}/{path}", params=payload if method == "GET" else None,
                                                data=payload if method == "POST" else None)
        except httpx.TransportError:
            raise MetaTransportError("Meta Graph API transport failure.") from None
        try:
            body = response.json()
        except ValueError as exc:
            raise MetaAPIError(f"Meta returned non-JSON response ({response.status_code})") from exc
        if response.is_error or "error" in body:
            error = body.get("error", {})
            # Deliberately omit request URL and token-bearing payload from error text.
            raise MetaAPIError(f"Meta API error {error.get('code', response.status_code)}: {error.get('type', 'APIError')}")
        return body
