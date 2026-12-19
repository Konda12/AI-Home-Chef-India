# AI HomeChef India

A Flask-based Indian recipe discovery site with a live OpenAI cooking assistant and optional Hindsight Cloud memory.

## Render environment variables

Set these in Render → AI-Home-Chef-India → Environment. Never commit secrets.

- `OPENAI_API_KEY`: a newly rotated OpenAI API key
- `OPENAI_BASE_URL`: leave empty for OpenAI
- `HOMECOOK_LLM_MODEL`: `gpt-4o-mini`
- `HINDSIGHT_API_KEY`: a newly rotated Hindsight Cloud API key
- `HINDSIGHT_BASE_URL`: `https://api.hindsight.ai`
- `HINDSIGHT_BANK_ID`: `ai home chef india`
- `HINDSIGHT_TIMEOUT_SECONDS`: `30`
- `OPENAI_TIMEOUT_SECONDS`: `45`
- `FLASK_SECRET_KEY`: a long random secret

Hindsight memory is opt-in. Each browser session gets a separate bank derived from the configured bank name, preventing anonymous visitors from recalling another browser's memories. The configured base bank remains the naming root.

## Run locally

```bash
python -m venv .venv
pip install -r requirements.txt
python -m app
```

The service exposes `/health`, `/api/status`, `/api/recipes`, and `/api/assistant`.

## Safety and limitations

AI cooking guidance can be wrong. Check quantities, food safety, and allergy risks. This app does not connect a verified human chef, provide medical advice, or certify dietary safety. Public multi-user production still needs proper account authentication, rate limiting, abuse controls, and privacy review.
