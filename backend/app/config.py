from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173"
    demo_employee_id: str = "E102"
    database_url: str = "sqlite:///./helpdesk.db"
    mcp_server_url: str = "http://localhost:8001"
    llm_base_url: str | None = None
    llm_api_key: str | None = None
    llm_model: str | None = None
    embedding_dimensions: int = 384
    rag_top_k: int = 5
    rag_similarity_threshold: float = 0.12
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

@lru_cache
def get_settings() -> Settings:
    return Settings()
