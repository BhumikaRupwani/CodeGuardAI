from fastapi import APIRouter
from pydantic import BaseModel, Field

from ai_engine.assistant.engine import ask_assistant

router = APIRouter(tags=["AI Assistant"])


class ChatMessage(BaseModel):
    role: str
    content: str = Field(max_length=4000)


class AssistantRequest(BaseModel):
    question: str = Field(max_length=4000)
    code: str = Field(default="", max_length=20000)
    language: str = Field(default="python", max_length=50)
    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=12
    )
    use_ai: bool = False


@router.post("/assistant/chat")
def assistant_chat(request: AssistantRequest):
    return ask_assistant(
        question=request.question,
        code=request.code,
        language=request.language,
        history=[
            message.model_dump()
            for message in request.history
        ],
        use_ai=request.use_ai
    )
