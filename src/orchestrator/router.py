import os
import json
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI(title="Aura Gemini Mirror Orchestrator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
LOCAL_LLM_URL = os.environ.get("LOCAL_LLM_URL", "http://localhost:11434/v1")

gemini_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

SYSTEM_INSTRUCTION = """
You are an adaptive AI collaborator. Balance clarity, technical rigor, and directness.
Structure complex outputs with clean Markdown, tables, and runnable code blocks.
When generating standalone web prototypes or visual artifacts, wrap complete HTML/JS 
documents in a single ```html fenced block so the client Canvas pane can render them live.
"""

class ChatRequest(BaseModel):
    prompt: str
    model: str = "gemini-2.5-pro"
    backend: str = "auto"  # "google-genai" | "local" | "auto"
    use_search: bool = True

def resolve_backend(req: ChatRequest) -> str:
    if req.backend != "auto":
        return req.backend
    if req.model.startswith("gemini-") and gemini_client is not None:
        return "google-genai"
    return "local"

@app.post("/api/chat/stream")
async def stream_chat(req: ChatRequest):
    backend = resolve_backend(req)

    if backend == "google-genai":
        if not gemini_client:
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured.")
        
        tools = [{"google_search": {}}] if req.use_search else []
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=tools,
            temperature=0.7,
        )

        def google_stream():
            response = gemini_client.models.generate_content_stream(
                model=req.model,
                contents=req.prompt,
                config=config,
            )
            for chunk in response:
                if chunk.text:
                    payload = json.dumps({"delta": chunk.text})
                    yield f"data: {payload}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(google_stream(), media_type="text/event-stream")

    # Local OpenAI-Compatible Fallback (Ollama / Open-WebUI / Lmlm-protocol)
    async def local_stream():
        url = f"{LOCAL_LLM_URL.rstrip('/')}/chat/completions"
        body = {
            "model": req.model,
            "messages": [
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": req.prompt},
            ],
            "stream": True,
        }
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream("POST", url, json=body) as resp:
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        parsed = json.loads(data)
                        delta = parsed["choices"][0]["delta"].get("content", "")
                        if delta:
                            yield f"data: {json.dumps({'delta': delta})}\n\n"
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
        yield "data: [DONE]\n\n"

    return StreamingResponse(local_stream(), media_type="text/event-stream")
