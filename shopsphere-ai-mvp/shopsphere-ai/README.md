# ShopSphere AI

A compact backend-only Agentic Web shopping MVP using FastAPI, Swagger, LangGraph, Amazon Bedrock Claude, Exa Search, and Docker.

## Current flow

`Request -> Bedrock requirement extraction -> Exa search -> normalization -> Bedrock recommendation`

This release intentionally omits Angular, A2A, email, Kubernetes, and Firecrawl. Those are clean follow-on increments after the core workflow works.

## Prerequisites

- Python 3.12 or Docker
- AWS credentials with `bedrock:InvokeModel`
- Access to the configured Claude model in Amazon Bedrock
- Exa API key

Do not commit credentials. Use an AWS profile, IAM role, or environment variables.

## Run with Docker

```bash
cp .env.example .env
# Add EXA_API_KEY and verify BEDROCK_MODEL_ID/AWS_REGION
docker compose up --build
```

Open:

- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

## Sample request

```bash
curl -X POST http://localhost:8000/api/v1/shop \
  -H 'Content-Type: application/json' \
  -d '{"query":"Find a 32-inch 4K USB-C monitor under $350","max_results":5}'
```

## Local run without Docker

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## Tests

```bash
pytest -q
```

## Next increments

1. Persist sessions and products in PostgreSQL.
2. Add deterministic scoring and source verification.
3. Add A2A simulated supplier agents.
4. Add Amazon SES email delivery.
5. Add Kubernetes manifests.
6. Add Firecrawl as an extraction fallback.
