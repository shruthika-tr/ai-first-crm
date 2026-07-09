from sqlalchemy.orm import Session

from app.agents.graph import compile_graph
from app.agents.schemas import AgentState, ChatResponse
from app.schemas.interaction import InteractionFormState


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = compile_graph()
    return _graph


def run_agent(
    db: Session,
    message: str,
    form_state: InteractionFormState | None = None,
    interaction_id: str | None = None,
) -> ChatResponse:
    """Execute the LangGraph agent and return a React-friendly response."""
    form = form_state or InteractionFormState()
    resolved_id = interaction_id or form.interaction_id

    initial_state: AgentState = {
        "user_message": message,
        "form_state": form.model_dump(),
        "interaction_id": resolved_id,
        "db_session": db,
    }

    graph = get_graph()
    final_state = graph.invoke(initial_state)

    response_data = final_state.get("response", {})
    form = InteractionFormState(**response_data.get("form", {}))

    return ChatResponse(
        message=response_data.get("message", "Done."),
        intent=response_data.get("intent"),
        tool_used=response_data.get("tool_used"),
        form=form,
        saved=response_data.get("saved", False),
        interaction_id=response_data.get("interaction_id"),
        history=response_data.get("history"),
        next_action=response_data.get("next_action"),
        professional_notes=response_data.get("professional_notes"),
    )
