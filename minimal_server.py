#!/usr/bin/env python3
"""
Minimal FastAPI server to test basic functionality
"""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Minimal Test Server", version="0.1.0")

class ChatMessage(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@app.get("/")
async def root():
    return {"message": "Minimal server is working!"}

@app.post("/chat")
async def chat(message: ChatMessage):
    """Minimal chat endpoint for testing"""
    return ChatResponse(
        response=f"*clears throat dramatically* 🎭\n\nHey Albert! You said: '{message.message}'\n\nI'm your goofy foodie friend, ready to help you discover amazing restaurants! 🍽️✨"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)