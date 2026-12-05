import base64
import json
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from google import genai
from google.genai import types
import httpx
from pydantic import BaseModel, Field

app = FastAPI(title="Aura Gemini Mirror Orchestrator", version="0.3.0")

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

ALLOWED_MIME_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp",
    "image/gif",
    "application/pdf",
}


class Attachment(BaseModel):
    name: str
    mime_type: str
    data_base64: str


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = ""
    attachments: list[Attachment] = Field(default_factory=list)


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)
    model: str = "gemini-2.5-pro"
    backend: Literal["auto", "google-genai", "local"] = "auto"
    use_search: bool = True


def resolve_backend(req: ChatRequest) -> str:
    if req.backend != "auto":
        return req.backend
    if req.model.startswith("gemini-") and gemini_client is not None:
        return "google-genai"
    return "local"


def decode_attachment(att: Attachment) -> tuple[bytes, str]:
    mime = att.mime_type.lower().strip()
    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported attachment MIME type '{att.mime_type}' for file '{att.name}'.",
        )
    # Strip optional data URI prefix if present
    raw_b64 = att.data_base64.split(",", 1)[-1]
    try:
        raw_bytes = base64.b64decode(raw_b64, validate=True)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid base64 payload for attachment '{att.name}'.",
        ) from exc
    return raw_bytes, mime


def to_genai_contents(messages: list[ChatMessage]) -> list[types.Content]:
    contents: list[types.Content] = []
    for msg in messages:
        genai_role = "model" if msg.role == "assistant" else "user"
        parts: list[types.Part] = []

        for att in msg.attachments:
            raw_bytes, mime = decode_attachment(att)
            parts.append(types.Part.from_bytes(data=raw_bytes, mime_type=mime))

        if msg.content:
            parts.append(types.Part.from_text(text=msg.content))
        elif not parts:
            parts.append(types.Part.from_text(text=""))

        contents.append(types.Content(role=genai_role, parts=parts))
    return contents


def to_local_messages(messages: list[ChatMessage]) -> list[dict]:
    formatted: list[dict] = [{"role": "system", "content": SYSTEM_INSTRUCTION}]
    for msg in messages:
        if not msg.attachments:
            formatted.append({"role": msg.role, "content": msg.content})
            continue

        # Build OpenAI-compatible multimodal content blocks where supported
        blocks: list[dict] = []
        for att in msg.attachments:
            _, mime = decode_attachment(att)
            raw_b64 = att.data_base64.split(",", 1)[-1]
            if mime.startswith("image/"):
                blocks.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{mime};base64,{raw_b64}"},
                })
            else:
                blocks.append({
                    "type": "text",
                    "text": f"[Attached file: {att.name} ({mime})]",
                })
        if msg.content:
            blocks.append({"type": "text", "text": msg.content})
        formatted.append({"role": msg.role, "content": blocks})
    return formatted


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
        contents = to_genai_contents(req.messages)

        def google_stream():
            response = gemini_client.models.generate_content_stream(
                model=req.model,
                contents=contents,
                config=config,
            )
            for chunk in response:
                if chunk.text:
                    yield f"data: {json.dumps({'delta': chunk.text})}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(google_stream(), media_type="text/event-stream")

    async def local_stream():
        url = f"{LOCAL_LLM_URL.rstrip('/')}/chat/completions"
        body = {
            "model": req.model,
            "messages": to_local_messages(req.messages),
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
