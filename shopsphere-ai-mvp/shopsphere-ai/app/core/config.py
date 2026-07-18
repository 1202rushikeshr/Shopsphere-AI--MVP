from functools import lru_cache
from pathlib import Path
import os
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)


class Settings(BaseSettings):
    app_name: str = "ShopSphere AI"
    environment: str = "local"
    # Accept multiple possible env var names for AWS region
    aws_region: str = Field("us-east-1", env=("AWS_REGION", "AWS_REGION_NAME", "AWS_DEFAULT_REGION"))
    # Accept either BEDROCK_MODEL_ID or MODEL from .env
    bedrock_model_id: str = Field("us.anthropic.claude-3-5-sonnet-20241022-v2:0", env=("BEDROCK_MODEL_ID", "MODEL"))
    exa_api_key: str = Field("", env=("EXA_API_KEY",))
    database_url: str = "sqlite:///./shopsphere.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    # Allow runtime overrides from AWS_* env vars if present
    # (boto3 itself uses AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY)
    return Settings()
