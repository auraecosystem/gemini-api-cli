# Aura Model Workspace

An independent model interaction workspace built around a provider-neutral Python gateway. Gemini is an optional cloud provider; local inference uses an OpenAI-compatible HTTP endpoint. The repository also includes a lightweight browser client and a Neovim pager template for long terminal output.

## Architecture

```text
Browser client
    |
    | same-origin HTTP + Server-Sent Events
    v
FastAPI model gateway
    |-- Google GenAI adapter (optional GEMINI_API_KEY)
    |-- OpenAI-compatible local adapter (LOCAL_LLM_URL)
    |-- request validation and attachment limits
    |
    +-- health and provider capability endpoints

Neovim pager template
    +-- bounded scrolling
    +-- incremental RPC line retrieval
    +-- safe buffer-local lifecycle
```

## Run locally

Python 3.10+ is required.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
cp .env.example .env
```

Set `GEMINI_API_KEY` in your environment or in a local, untracked `.env` file if you intend to use Gemini. The application does not load dotenv files automatically; export the variables in your shell or configure them in your process manager.

Start the server:

```sh
uvicorn src.orchestrator.router:app --host 127.0.0.1 --port 8080
```

Open `http://127.0.0.1:8080`. The API health endpoint is `/healthz`; provider availability is reported by `/api/providers`.

## Local inference

Point `LOCAL_LLM_URL` at an OpenAI-compatible `/v1` endpoint, for example:

```sh
LOCAL_LLM_URL=http://127.0.0.1:11434/v1
```

Choose **Local OpenAI-compatible** in the UI and enter the model identifier accepted by that endpoint. The adapter expects `POST /chat/completions` with streaming enabled.

## Docker

```sh
cp .env.example .env
# Edit .env only on your machine; it is ignored by Git.
docker compose up --build
```

The container listens on port 8080. On Linux, Docker Compose maps `host.docker.internal` to the host gateway for a local model server. Override `LOCAL_LLM_URL` when your inference endpoint is elsewhere.

## API

`POST /api/chat/stream` accepts a JSON body:

```json
{
  "messages": [
    {"role": "user", "content": "Explain vector databases", "attachments": []}
  ],
  "model": "gemini-2.5-pro",
  "backend": "auto",
  "use_search": false
}
```

The response is Server-Sent Events. Text deltas use `{"delta":"..."}`; failures use `{"error":{"message":"..."}}`; completion uses `{"done":true}`.

Supported attachments are PNG, JPEG, WebP, GIF and PDF, limited to 10 MiB each. Images are passed to providers; the local adapter labels PDF attachments but does not extract their text.

## Security boundaries

- Never commit `.env`, API keys, certificates, or local credentials.
- Rotate any credential that has ever been committed, even if the file is later deleted.
- CORS defaults to loopback development origins; set `AURA_CORS_ORIGINS` explicitly for another deployment.
- The HTML artifact preview runs in an iframe without same-origin privileges and with a restrictive Content Security Policy. Network access and external assets are intentionally unavailable in the preview.
- The gateway does not implement user authentication or per-user quotas. Keep it bound to a trusted network until an authentication and authorization layer is added before public exposure.

## Validation and tests

```sh
python scripts/validate_schemas.py
pytest -q
```

CI validates the manifest and runs the test suite on Python 3.11 and 3.12.

## Project identity

Aura Model Workspace is an independent implementation. It uses Gemini through the supported API when configured; it is not Google's Gemini website or a copy of Google's proprietary application.
