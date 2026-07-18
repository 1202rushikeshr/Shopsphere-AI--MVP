import httpx
from app.core.config import get_settings


class ExaService:
    BASE_URL = "https://api.exa.ai/search"

    async def search(self, query: str, num_results: int = 5) -> list[dict]:
        api_key = get_settings().exa_api_key
        if not api_key:
            raise RuntimeError("EXA_API_KEY is not configured")

        payload = {
            "query": query,
            "type": "auto",
            "numResults": num_results,
            "contents": {"text": {"maxCharacters": 2500}, "highlights": True},
        }
        headers = {"x-api-key": api_key, "content-type": "application/json"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.BASE_URL, json=payload, headers=headers)
            response.raise_for_status()
            return response.json().get("results", [])
