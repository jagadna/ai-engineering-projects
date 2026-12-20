from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from functools import lru_cache

class Settings(BaseSettings):

    # Application configuration
    app_name: str = "Enterprise IT Support Copilot"
    app_env: str = "development"

    # API keys
    groq_api_key: SecretStr
    pinecone_api_key: SecretStr
    tavily_api_key: SecretStr

    # Model configuration
    llm_model: str = "openai/gpt-oss-20b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Vector database configuration
    pinecone_index_name: str = "enterprise-it-copilot"

    # Retrieval configuration
    top_k: int = 4
    max_retries: int = 1

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

if __name__ == "__main__":
    settings1 = get_settings()
    settings2 = get_settings()

    print(settings1 is settings2)
    print(get_settings.cache_info())