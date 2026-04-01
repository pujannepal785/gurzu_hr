from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class ModelOption(BaseModel):
    id: str  
    display_name: str
    provider: str


class Settings(BaseSettings):
    # MongoDB
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "unified_platform"

    # LLM — DEFAULT_MODEL must be set in .env, no hardcoded fallback
    DEFAULT_MODEL: str
    OPENAI_MODEL: str | None = None
    AVAILABLE_MODELS: list[ModelOption] = [
        ModelOption(
            id="claude-sonnet-4-6",
            display_name="Claude Sonnet 4.6",
            provider="Anthropic",
        ),
        ModelOption(
            id="claude-opus-4-6", display_name="Claude Opus 4.6", provider="Anthropic"
        ),
        ModelOption(id="gpt-4o", display_name="GPT-4o", provider="OpenAI"),
        ModelOption(id="gpt-4o-mini", display_name="GPT-4o Mini", provider="OpenAI"),
        ModelOption(
            id="gemini/gemini-1.5-pro", display_name="Gemini 1.5 Pro", provider="Google"
        ),
        ModelOption(
            id="groq/llama-3.1-70b-versatile",
            display_name="LLaMA 3.1 70B (Groq)",
            provider="Groq",
        ),
    ]

    # Auth
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    # API Keys (add per provider as needed)
    ANTHROPIC_API_KEY: str = ""
    OPENAI_KEY: str = ""
    GOOGLE_API_KEY: str = ""
    GROQ_API_KEY: str = ""

    GMAIL_CREDENTIALS_PATH: str = "credentials.json"
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
