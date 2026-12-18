import httpx
from urllib.parse import urlencode
from app.config import get_settings

class MetaOAuthError(RuntimeError):
    pass

def authorization_url(state: str) -> str:
    s = get_settings()
    if not s.meta_app_id or not s.meta_redirect_uri:
        raise RuntimeError("Meta App ID and redirect URI must be configured.")
    params = {
        "client_id": s.meta_app_id,
        "redirect_uri": s.meta_redirect_uri,
        "state": state,
        "response_type": "code",
        "scope": s.meta_oauth_scopes,
    }
    return "https://www.facebook.com/" + s.meta_graph_version + "/dialog/oauth?" + urlencode(params)

async def _token_request(params: dict) -> dict:
    s = get_settings()
    url = f"https://graph.facebook.com/{s.meta_graph_version}/oauth/access_token"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
            response = await client.get(url, params=params)
    except httpx.TransportError:
        raise MetaOAuthError("Meta OAuth network request failed.") from None
    try:
        data = response.json()
    except ValueError as exc:
        raise MetaOAuthError("Meta token endpoint returned a non-JSON response.") from exc
    if response.is_error or "error" in data or not data.get("access_token"):
        error = data.get("error", {})
        raise MetaOAuthError(f"Meta OAuth failed ({error.get('code', response.status_code)}).")
    return data

async def exchange_code(code: str) -> dict:
    s = get_settings()
    if not all([s.meta_app_id, s.meta_app_secret, s.meta_redirect_uri]):
        raise RuntimeError("Meta OAuth application settings are incomplete.")
    short = await _token_request({
        "client_id": s.meta_app_id, "client_secret": s.meta_app_secret,
        "redirect_uri": s.meta_redirect_uri, "code": code,
    })
    long_lived = await _token_request({
        "grant_type": "fb_exchange_token", "client_id": s.meta_app_id,
        "client_secret": s.meta_app_secret, "fb_exchange_token": short["access_token"],
    })
    return long_lived

async def graph_get(path: str, access_token: str, params: dict | None = None) -> dict:
    s = get_settings()
    query = dict(params or {})
    query["access_token"] = access_token
    url = f"https://graph.facebook.com/{s.meta_graph_version}/{path.lstrip('/')}"
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
            response = await client.get(url, params=query)
    except httpx.TransportError:
        raise MetaOAuthError("Meta Graph API network request failed.") from None
    try:
        data = response.json()
    except ValueError as exc:
        raise MetaOAuthError("Meta Graph API returned a non-JSON response.") from exc
    if response.is_error or "error" in data:
        error = data.get("error", {})
        raise MetaOAuthError(f"Meta Graph API error ({error.get('code', response.status_code)}).")
    return data

async def discover_account(access_token: str) -> tuple[dict, list[dict], list[str]]:
    me = await graph_get("me", access_token, {"fields": "id,name"})
    permissions_data = await graph_get("me/permissions", access_token)
    permissions = [x.get("permission") for x in permissions_data.get("data", [])
                   if x.get("status") == "granted" and x.get("permission")]
    pages_data = await graph_get("me/accounts", access_token,
        {"fields": "id,name,access_token,tasks", "limit": 100})
    pages = pages_data.get("data", [])
    return me, pages, permissions
