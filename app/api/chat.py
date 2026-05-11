import json
import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.core.llm import get_streaming_chat_model, stream_response
from app.models.schemas import ChatRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/")
async def chat_endpoint(request: ChatRequest):
    from app.config import settings

    if not settings.LLM_API_KEY or settings.LLM_API_KEY == "your-api-key-here":
        raise HTTPException(
            status_code=400,
            detail="LLM_API_KEY is not configured. Please set it in .env file.",
        )

    try:
        chat_model = get_streaming_chat_model()
    except Exception as e:
        logger.error(f"Failed to create chat model: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initialize LLM: {str(e)}",
        )

    async def event_stream():
        try:
            async for event in stream_response(chat_model, request.message):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            error_event = {"type": "error", "content": str(e)}
            yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
    )