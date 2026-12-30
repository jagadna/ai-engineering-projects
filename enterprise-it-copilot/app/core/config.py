from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from functools import lru_cache
from typing import Self
from pydantic import Field, model_validator

class Settings(BaseSettings):

    # Application configuration
    app_name: str = "Enterprise IT Support Copilot"
    app_env: str = "development"

    # API keys
    groq_api_key: SecretStr
    pinecone_api_key: SecretStr
    tavily_api_key: SecretStr
    
    # Observability configuration
    langsmith_tracing: bool = False
    langsmith_api_key: SecretStr | None = None
    langsmith_project: str = "enterprise-it-copilot-dev"

    # Model configuration
    llm_model: str = "openai/gpt-oss-20b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    # Reranking configuration
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L6-v2"

    # Context optimization configuration
    reranker_threshold: float = 0.0

    # Vector database configuration
    pinecone_index_name: str = "enterprise-it-copilot"

    # Retrieval configuration
    top_k: int = 4
    max_retries: int = 1

    # Text splitting configuration
    chunk_size: int = Field(default=200, gt=0)
    chunk_overlap: int = Field(default=30, ge=0)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


@model_validator(mode="after")
def validate_chunk_settings(self) -> Self:

    if self.chunk_overlap >= self.chunk_size:
        raise ValueError(
            "chunk_overlap must be smaller than chunk_size"
        )

    return self

if __name__ == "__main__":
    settings1 = get_settings()
    settings2 = get_settings()

    print(settings1 is settings2)
    print(get_settings.cache_info())