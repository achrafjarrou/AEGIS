"""
AEGIS Streaming API
────────────────────
Server-Sent Events (SSE) endpoint for real-time GPT-4o streaming.
Also handles WebSocket for bidirectional live sessions.
"""
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import json
import asyncio

from app.services.ai_service import ai_service
from app.ml.scoring_pipeline import scoring_pipeline

router = APIRouter(prefix="/stream", tags=["Streaming"])


class ChatRequest(BaseModel):
    messages: list[dict]
    interview_type: str = "behavioral"
    company: Optional[str] = None
    role: Optional[str] = None
    difficulty: str = "medium"


class ScoreRequest(BaseModel):
    messages: list[dict]
    interview_type: str = "behavioral"
    company: Optional[str] = None
    role: Optional[str] = None
    integrity_score: float = 100.0


class HintRequest(BaseModel):
    messages: list[dict]
    hint_level: int = 1
    interview_type: str = "coding"


class AIDetectRequest(BaseModel):
    text: str


# ── SSE Streaming ────────────────────────────────────────────────────────────

@router.post("/chat")
async def stream_chat(payload: ChatRequest):
    """
    Stream GPT-4o response token by token via Server-Sent Events.
    
    Client usage:
        const es = new EventSource('/api/stream/chat', {method:'POST', body: JSON.stringify(payload)});
        
    Or with fetch + ReadableStream (preferred for POST):
        const res = await fetch('/api/stream/chat', {method:'POST', ...});
        for await (const chunk of res.body) { ... }
    """
    async def event_generator():
        try:
            async for token in ai_service.stream_response(
                messages=payload.messages,
                interview_type=payload.interview_type,
                company=payload.company,
                role=payload.role,
                difficulty=payload.difficulty,
            ):
                # SSE format: "data: <content>\n\n"
                yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@router.post("/score")
async def score_session(payload: ScoreRequest):
    """Score session via GPT-4o Function Calling + ML calibration."""
    raw = await ai_service.score_interview(
        messages=payload.messages,
        interview_type=payload.interview_type,
        company=payload.company,
        role=payload.role,
    )
    calibration = scoring_pipeline.calibrate(
        raw_score=raw["overall_score"],
        messages=payload.messages,
        integrity_score=payload.integrity_score,
    )
    raw["calibrated_score"] = calibration["calibrated_score"]
    raw["percentile"] = calibration["percentile"]
    raw["calibration"] = calibration
    return raw


@router.post("/hint")
async def get_hint(payload: HintRequest):
    """Generate a contextual hint for coding interviews."""
    hint = await ai_service.generate_hint(
        messages=payload.messages,
        hint_level=payload.hint_level,
        interview_type=payload.interview_type,
    )
    return {"hint": hint, "level": payload.hint_level}


@router.post("/detect-ai")
async def detect_ai_text(payload: AIDetectRequest):
    """Detect whether text was likely AI-generated."""
    result = scoring_pipeline.detect_ai_text(payload.text)
    return result


# ── WebSocket (Live Sessions) ────────────────────────────────────────────────

class ConnectionManager:
    def __init__(self):
        self.active: dict[str, WebSocket] = {}

    async def connect(self, session_id: str, ws: WebSocket):
        await ws.accept()
        self.active[session_id] = ws

    def disconnect(self, session_id: str):
        self.active.pop(session_id, None)

    async def send_json(self, session_id: str, data: dict):
        ws = self.active.get(session_id)
        if ws:
            await ws.send_json(data)


manager = ConnectionManager()


@router.websocket("/ws/{session_id}")
async def websocket_session(session_id: str, ws: WebSocket):
    """
    WebSocket endpoint for bidirectional live interview sessions.
    
    Protocol:
      Client → Server: {"type": "message", "content": "..."}
                       {"type": "end_session"}
                       {"type": "hint", "level": 1}
      
      Server → Client: {"type": "token", "content": "..."}
                       {"type": "done"}
                       {"type": "score", "data": {...}}
                       {"type": "error", "message": "..."}
    """
    await manager.connect(session_id, ws)
    messages_history = []

    try:
        while True:
            data = await ws.receive_json()
            msg_type = data.get("type")

            if msg_type == "message":
                user_content = data.get("content", "")
                messages_history.append({"role": "user", "content": user_content})

                # Stream AI response
                full_response = ""
                async for token in ai_service.stream_response(
                    messages=messages_history,
                    interview_type=data.get("interview_type", "behavioral"),
                    company=data.get("company"),
                    role=data.get("role"),
                    difficulty=data.get("difficulty", "medium"),
                ):
                    full_response += token
                    await ws.send_json({"type": "token", "content": token})

                await ws.send_json({"type": "done"})
                messages_history.append({"role": "assistant", "content": full_response})

                # Live scoring every 2 user messages
                user_count = sum(1 for m in messages_history if m["role"] == "user")
                if user_count % 2 == 0 and user_count > 0:
                    score_task = asyncio.create_task(
                        ai_service.score_interview(
                            messages=messages_history,
                            interview_type=data.get("interview_type", "behavioral"),
                        )
                    )
                    try:
                        score = await asyncio.wait_for(score_task, timeout=15)
                        await ws.send_json({"type": "score", "data": score})
                    except asyncio.TimeoutError:
                        pass

            elif msg_type == "hint":
                hint = await ai_service.generate_hint(
                    messages=messages_history,
                    hint_level=data.get("level", 1),
                    interview_type=data.get("interview_type", "coding"),
                )
                await ws.send_json({"type": "hint", "content": hint})

            elif msg_type == "end_session":
                await ws.send_json({"type": "session_ended"})
                break

    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(session_id)
