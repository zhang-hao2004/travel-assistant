"""Application configuration management."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # API Keys
    dashscope_api_key: str = ""
    zhipu_api_key: str = ""
    deepseek_api_key: str = ""

    # Vision Model Config
    vision_primary: str = "qwen-vl-max"
    vision_fallback: str = "glm-4v-plus-0111"
    vision_max_tokens: int = 1024
    vision_temperature: float = 0.3

    # LLM Config
    llm_model: str = "deepseek-chat"
    llm_base_url: str = "https://api.deepseek.com/v1"

    # RAG
    chroma_db_path: str = "./chroma_data"
    embedding_model: str = "BAAI/bge-small-zh"

    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"


settings = Settings()
