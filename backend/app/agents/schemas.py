from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field

from app.schemas.interaction import InteractionFormState


IntentType = Literal[
    "log_interaction",
    "edit_interaction",
    "hcp_history",
    "next_best_action",
    "interaction_summary",
]


class AgentState(TypedDict, total=False):
    user_message: str
    intent: IntentType
    form_state: dict[str, Any]
    interaction_id: str | None
    db_session: Any
    tool_result: dict[str, Any]
    response: dict[str, Any]
    error: str | None


class ChatRequest(BaseModel):
    message: str
    form_state: InteractionFormState | None = None
    interaction_id: str | None = None
    session_id: str | None = None


class ChatResponse(BaseModel):
    message: str
    intent: IntentType | None = None
    tool_used: str | None = None
    form: InteractionFormState
    saved: bool = False
    interaction_id: str | None = None
    history: list[dict[str, Any]] | None = None
    next_action: dict[str, str] | None = None
    professional_notes: str | None = None


class RouterOutput(BaseModel):
    intent: IntentType = Field(description="Classified user intent")
