import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI(title="Aura Gemini Mirror Orchestrator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

SYSTEM_INSTRUCTION = """
You are an adaptive AI collaborator. Balance clarity, technical rigor, 
and directness. Structure complex outputs with clean Markdown, tables, 
and executable code blocks.
"""

class ChatRequest(BaseModel):
    prompt: str
    model: str = "gemini-2.5-pro"
    use_search: bool = True

@app.post("/api/chat/stream")
async def stream_chat(req: ChatRequest):
    tools = [{"google_search": {}}] if req.use_search else []
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=tools,
        temperature=0.7,
    )

    def event_generator():
        response = client.models.generate_content_stream(
            model=req.model,
            contents=req.prompt,
            config=config,
        )
        for chunk in response:
            if chunk.text:
                yield f"data: {chunk.text}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
