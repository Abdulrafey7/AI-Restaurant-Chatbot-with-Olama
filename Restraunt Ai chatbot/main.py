from fastapi import FastAPI
from pydantic import BaseModel
import requests
import uuid
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

chat_sessions = {}
MAX_HISTORY = 6


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read()

class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None

@app.post("/chat")
def chat(request: ChatRequest):

    # Create or reuse session
    session_id = request.session_id or str(uuid.uuid4())

    if session_id not in chat_sessions:
        chat_sessions[session_id] = []

    history = chat_sessions[session_id]

    # Add user message
    history.append(f"Customer: {request.message}")

    # Keep history short
    history = history[-MAX_HISTORY:]
    chat_sessions[session_id] = history

    prompt = SYSTEM_PROMPT + "\n" + "\n".join(history) + "\nAssistant:"

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )

    ai_reply = response.json()["response"]

    # Save AI response
    chat_sessions[session_id].append(f"Assistant: {ai_reply}")

    return {
        "reply": ai_reply,
        "session_id": session_id
    }

