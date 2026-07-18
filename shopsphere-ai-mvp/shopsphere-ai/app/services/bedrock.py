import json
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from app.core.config import get_settings


class BedrockService:
    def __init__(self) -> None:
        settings = get_settings()
        self.model_id = settings.bedrock_model_id
        self.client = boto3.client("bedrock-runtime", region_name=settings.aws_region)

    def converse_json(self, prompt: str) -> dict:
        try:
            response = self.client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": prompt}]}],
                inferenceConfig={"temperature": 0.1, "maxTokens": 1200},
            )
            text = response["output"]["message"]["content"][0]["text"]
            start, end = text.find("{"), text.rfind("}")
            if start == -1 or end == -1:
                raise ValueError("Model did not return JSON")
            return json.loads(text[start : end + 1])
        except (BotoCoreError, ClientError, ValueError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Bedrock request failed: {exc}") from exc

    def converse_text(self, prompt: str) -> str:
        try:
            response = self.client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": prompt}]}],
                inferenceConfig={"temperature": 0.2, "maxTokens": 800},
            )
            return response["output"]["message"]["content"][0]["text"].strip()
        except (BotoCoreError, ClientError) as exc:
            raise RuntimeError(f"Bedrock request failed: {exc}") from exc
