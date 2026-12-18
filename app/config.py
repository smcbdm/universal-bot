from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "Universal Bot"
    app_env: str = "development"
    app_secret_key: str
    admin_api_key: str
    database_url: str
    redis_url: str = "redis://localhost:6379/0"
    meta_graph_version: str = "v27.0"
    meta_app_id: str = ""
    meta_app_secret: str = ""
    meta_redirect_uri: str = ""
    meta_webhook_callback_url: str = ""
    meta_oauth_scopes: str = "pages_show_list,pages_read_engagement,pages_manage_posts,pages_manage_engagement,pages_manage_metadata,user_posts,read_insights"
    search_base_url: str = ""
    search_language: str = "vi"
    global_automation_enabled: bool = False
    publishing_enabled: bool = False
    interaction_enabled: bool = False
    ai_base_url: str = ""
    ai_api_key: str = ""
    ai_model: str = ""
    ai_timeout_seconds: int = 45
    meta_webhook_verify_token: str = ""
    meta_access_token_encryption_key: str = ""
    cors_origins: str = "http://localhost:8000"

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

@lru_cache
def get_settings() -> Settings:
    return Settings()
