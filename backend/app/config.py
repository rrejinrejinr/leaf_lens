# backend/app/config.py
"""Application settings.

Every setting has a safe default, and can be overridden by an environment
variable or by a line in the backend/.env file (see .env.example).

Run uvicorn and pytest from the backend/ folder so that ".env" is found.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Application settings ---
    APP_NAME: str = "AI Agriculture Disease Detection & Knowledge Assistant"
    APP_ENV: str = "development"  # "development" or "production"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- Server and CORS settings ---
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    # Browser origins allowed to call the API, separated by commas.
    CORS_ORIGINS: str = "http://localhost:5173"

    # --- Database settings ---
    DATABASE_URL: str = "sqlite:///./agri_assistant.db"

    # --- Storage and ML/RAG paths (relative to the backend/ folder) ---
    UPLOAD_DIR: str = "./storage/uploads"
    KNOWLEDGE_BASE_DIR: str = "./storage/knowledge_base"
    FAISS_INDEX_DIR: str = "./storage/faiss_index"
    MODEL_WEIGHTS_PATH: str = "../ml/artifacts/mobilenetv2_plant_disease.pth"

    # --- Groq LLM settings ---
    # The key stays on the backend. It is empty until you put a real one in .env.
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # --- Image upload limits (used by upload validation) ---
    MAX_UPLOAD_MB: int = 5
    MIN_IMAGE_SIDE: int = 64  # smallest allowed width or height, in pixels
    MAX_IMAGE_PIXELS: int = 25_000_000  # guards against huge "decompression bomb" images

    @property
    def cors_origins_list(self) -> list[str]:
        """Turn "http://a.com, http://b.com" into ["http://a.com", "http://b.com"]."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    # Read values from the .env file; ignore variables we do not define.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Create the Settings object once and reuse it everywhere."""
    return Settings()


settings = get_settings()