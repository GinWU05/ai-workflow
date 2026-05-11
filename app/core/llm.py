from collections.abc import AsyncGenerator

from langchain_openai import ChatOpenAI

from app.config import settings


def get_chat_model() -> ChatOpenAI:
    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL,
    )


def get_streaming_chat_model() -> ChatOpenAI:
    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        base_url=settings.LLM_BASE_URL,
        model=settings.LLM_MODEL,
        streaming=True,
    )


async def stream_response(chat_model: ChatOpenAI, message: str) -> AsyncGenerator[dict, None]:
    from langchain_core.messages import HumanMessage

    async for chunk in chat_model.astream([HumanMessage(content=message)]):
        if chunk.content:
            yield {"content": chunk.content, "type": "chunk"}

    yield {"type": "done"}