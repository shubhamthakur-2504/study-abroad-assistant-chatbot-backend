from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "study-abroad-assistant"
    ENV: str = "dev"


    # Database
    DATABASE_URL: str = Field(..., env="DATABASE_URL")

    # client frontend
    CLIENT_FRONTEND_URL: str = Field(..., env="CLIENT_FRONTEND_URL")

    # JWT / Security
    ACCESS_SECRET_KEY: str = Field(..., env="ACCESS_SECRET_KEY")
    REFRESH_SECRET_KEY: str = Field(..., env="REFRESH_SECRET_KEY")
    ALGORITHM: str = "HS256"
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15


    # Gemini 
    GEMINI_API_KEY: str = Field(..., env="GEMINI_API_KEY")
    GEMINI_MODEL: str = "gemini-2.5-flash"


    # Qdrant / Vector DB
    QDRANT_URL: str = Field(..., env="QDRANT_URL")
    QDRANT_API_KEY: str = Field(..., env="QDRANT_API_KEY")


    # LangSmith
    ENABLE_LANGCHAIN_TRACING: bool = True
    LANGCHAIN_ENDPOINT: str | None = None
    LANGCHAIN_API_KEY: str = Field(..., env="LANGCHAIN_API_KEY")
    LANGCHAIN_PROJECT: str = Field("study-abroad-assistant", env="LANGCHAIN_PROJECT")


    class Config:
        env_file = ".env"


settings = Settings()