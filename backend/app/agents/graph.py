from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph

from app.agents.prompts import ROUTER_SYSTEM_PROMPT
from app.agents.schemas import AgentState, IntentType, RouterOutput
from app.config import get_settings
from app.schemas.interaction import InteractionFormState
from app.tools import tools as agent_tools


def _get_llm() -> ChatGroq:
    settings = get_settings()
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0,
    )


def router_node(state: AgentState) -> AgentState:
    """Classify user intent using Groq LLM."""
    llm = _get_llm()
    structured_llm = llm.with_structured_output(RouterOutput)

    result: RouterOutput = structured_llm.invoke(
        [
            SystemMessage(content=ROUTER_SYSTEM_PROMPT),
            HumanMessage(content=state["user_message"]),
        ]
    )

    return {**state, "intent": result.intent}


def route_by_intent(state: AgentState) -> IntentType:
    return state.get("intent", "log_interaction")


def log_interaction_node(state: AgentState) -> AgentState:
    form = InteractionFormState(**state.get("form_state", {}))
    result = agent_tools.log_interaction_tool(
        state["db_session"],
        state["user_message"],
        form,
    )
    return {**state, "tool_result": result}


def edit_interaction_node(state: AgentState) -> AgentState:
    form = InteractionFormState(**state.get("form_state", {}))
    result = agent_tools.edit_interaction_tool(
        state["db_session"],
        state["user_message"],
        form,
        state.get("interaction_id"),
    )
    return {**state, "tool_result": result}


def hcp_history_node(state: AgentState) -> AgentState:
    form = InteractionFormState(**state.get("form_state", {}))
    result = agent_tools.hcp_history_tool(
        state["db_session"],
        state["user_message"],
        form,
    )
    return {**state, "tool_result": result}


def next_best_action_node(state: AgentState) -> AgentState:
    form = InteractionFormState(**state.get("form_state", {}))
    result = agent_tools.next_best_action_tool(
        state["db_session"],
        form,
        state.get("interaction_id"),
    )
    return {**state, "tool_result": result}


def interaction_summary_node(state: AgentState) -> AgentState:
    form = InteractionFormState(**state.get("form_state", {}))
    interaction_id = state.get("interaction_id") or form.interaction_id
    result = agent_tools.interaction_summary_tool(
        state["db_session"],
        form,
        interaction_id,
    )
    return {**state, "tool_result": result}


def format_response_node(state: AgentState) -> AgentState:
    """Build React-friendly JSON response."""
    tool_result = state.get("tool_result", {})
    form_data = tool_result.get("form", state.get("form_state", {}))

    response = {
        "message": tool_result.get("message", "Done."),
        "intent": state.get("intent"),
        "tool_used": state.get("intent"),
        "form": form_data,
        "saved": tool_result.get("saved", False),
        "interaction_id": tool_result.get("interaction_id", state.get("interaction_id")),
        "history": tool_result.get("history"),
        "next_action": tool_result.get("next_action"),
        "professional_notes": tool_result.get("professional_notes"),
    }

    return {**state, "response": response}


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("router", router_node)
    graph.add_node("log_interaction", log_interaction_node)
    graph.add_node("edit_interaction", edit_interaction_node)
    graph.add_node("hcp_history", hcp_history_node)
    graph.add_node("next_best_action", next_best_action_node)
    graph.add_node("interaction_summary", interaction_summary_node)
    graph.add_node("format_response", format_response_node)

    graph.add_edge(START, "router")

    graph.add_conditional_edges(
        "router",
        route_by_intent,
        {
            "log_interaction": "log_interaction",
            "edit_interaction": "edit_interaction",
            "hcp_history": "hcp_history",
            "next_best_action": "next_best_action",
            "interaction_summary": "interaction_summary",
        },
    )

    graph.add_edge("log_interaction", "format_response")
    graph.add_edge("edit_interaction", "format_response")
    graph.add_edge("hcp_history", "format_response")
    graph.add_edge("next_best_action", "format_response")
    graph.add_edge("interaction_summary", "format_response")
    graph.add_edge("format_response", END)

    return graph


def compile_graph():
    return build_graph().compile()
