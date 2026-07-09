import json
import uuid
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from sqlalchemy.orm import Session

from app.agents.prompts import (
    EDIT_INTERACTION_PROMPT,
    EXTRACT_INTERACTION_PROMPT,
    HCP_HISTORY_RESPONSE_PROMPT,
    INTERACTION_SUMMARY_PROMPT,
    NEXT_BEST_ACTION_PROMPT,
    get_today,
)
from app.config import get_settings
from app.schemas.interaction import (
    ExtractedInteraction,
    FieldEdit,
    InteractionFormState,
    InteractionSummary,
    InteractionUpdate,
    NextBestAction,
)
from app.services import interaction_service


def _get_llm() -> ChatGroq:
    settings = get_settings()
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0.1,
    )


def _parse_json_response(content: str) -> dict[str, Any]:
    text = content.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        if text.startswith("json"):
            text = text[4:].strip()
    return json.loads(text)


def _merge_extraction(form: InteractionFormState, extracted: ExtractedInteraction) -> InteractionFormState:
    data = form.model_dump()
    for key, value in extracted.model_dump(exclude_none=True).items():
        if value is not None:
            data[key] = value
    return InteractionFormState(**data)


def log_interaction_tool(
    db: Session,
    user_message: str,
    form_state: InteractionFormState,
) -> dict[str, Any]:
    """Extract entities using Groq LLM, save to PostgreSQL, return structured JSON."""
    llm = _get_llm()
    structured_llm = llm.with_structured_output(ExtractedInteraction)

    prompt = EXTRACT_INTERACTION_PROMPT.format(today=get_today())
    extracted: ExtractedInteraction = structured_llm.invoke(
        [
            SystemMessage(content=prompt),
            HumanMessage(content=user_message),
        ]
    )

    updated_form = _merge_extraction(form_state, extracted)
    saved = interaction_service.create_from_form_state(db, updated_form)

    updated_form.interaction_id = str(saved.id)

    return {
        "form": updated_form.model_dump(),
        "saved": True,
        "interaction_id": str(saved.id),
        "extracted": extracted.model_dump(),
        "message": f"Logged interaction with {updated_form.hcp_name or 'HCP'} successfully.",
    }


def edit_interaction_tool(
    db: Session,
    user_message: str,
    form_state: InteractionFormState,
    interaction_id: str | None,
) -> dict[str, Any]:
    """Parse edit command and update only the specified field."""
    llm = _get_llm()
    structured_llm = llm.with_structured_output(FieldEdit)

    prompt = EDIT_INTERACTION_PROMPT.format(form_state=form_state.model_dump_json())
    edit: FieldEdit = structured_llm.invoke(
        [
            SystemMessage(content=prompt),
            HumanMessage(content=user_message),
        ]
    )

    parsed_id = uuid.UUID(interaction_id) if interaction_id else None
    updated_form, saved = interaction_service.update_form_field(
        db,
        parsed_id,
        form_state,
        edit.field,
        edit.value,
    )

    if saved:
        updated_form.interaction_id = str(saved.id)

    return {
        "form": updated_form.model_dump(),
        "saved": saved is not None,
        "interaction_id": updated_form.interaction_id,
        "field_updated": edit.field,
        "new_value": edit.value,
        "message": f"Updated {edit.field.replace('_', ' ')} to \"{edit.value}\".",
    }


def hcp_history_tool(
    db: Session,
    user_message: str,
    form_state: InteractionFormState,
) -> dict[str, Any]:
    """Fetch previous interactions from PostgreSQL for the HCP."""
    llm = _get_llm()

    hcp_name = form_state.hcp_name
    if not hcp_name:
        extract_llm = llm.with_structured_output(ExtractedInteraction)
        extracted: ExtractedInteraction = extract_llm.invoke(
            [
                SystemMessage(content="Extract only the HCP name from this message."),
                HumanMessage(content=user_message),
            ]
        )
        hcp_name = extracted.hcp_name

    if not hcp_name:
        return {
            "form": form_state.model_dump(),
            "saved": False,
            "history": [],
            "message": "Please specify an HCP name to look up interaction history.",
        }

    history = interaction_service.get_hcp_history(db, hcp_name)
    history_data = [
        {
            "id": str(h.id),
            "date": h.interaction_date.isoformat(),
            "type": h.interaction_type,
            "products": h.topics_discussed,
            "sentiment": h.sentiment,
            "summary": h.outcomes,
            "follow_up": h.follow_up_actions,
        }
        for h in history
    ]

    summary_prompt = HCP_HISTORY_RESPONSE_PROMPT.format(
        hcp_name=hcp_name,
        interactions_json=json.dumps(history_data, indent=2),
    )
    summary_response = llm.invoke([HumanMessage(content=summary_prompt)])

    return {
        "form": form_state.model_dump(),
        "saved": False,
        "history": history_data,
        "message": summary_response.content,
        "hcp_name": hcp_name,
    }


def next_best_action_tool(
    db: Session,
    form_state: InteractionFormState,
    interaction_id: str | None,
) -> dict[str, Any]:
    """Use Groq to recommend the next sales action."""
    llm = _get_llm()
    structured_llm = llm.with_structured_output(NextBestAction)

    interaction_context = form_state.model_dump_json()
    history_context = "No prior history available."

    if form_state.hcp_name:
        history = interaction_service.get_hcp_history(db, form_state.hcp_name, limit=5)
        if history:
            history_context = json.dumps(
                [
                    {
                        "date": h.interaction_date.isoformat(),
                        "products": h.topics_discussed,
                        "sentiment": h.sentiment,
                        "follow_up": h.follow_up_actions,
                    }
                    for h in history
                ],
                indent=2,
            )

    prompt = NEXT_BEST_ACTION_PROMPT.format(
        interaction_context=interaction_context,
        history_context=history_context,
    )
    recommendation: NextBestAction = structured_llm.invoke(
        [
            SystemMessage(content=prompt),
            HumanMessage(content="Recommend the next best sales action."),
        ]
    )

    return {
        "form": form_state.model_dump(),
        "saved": False,
        "interaction_id": interaction_id,
        "next_action": recommendation.model_dump(),
        "message": f"Recommended action: {recommendation.action}",
    }


def interaction_summary_tool(
    db: Session,
    form_state: InteractionFormState,
    interaction_id: str | None,
) -> dict[str, Any]:
    """Summarize the interaction into professional CRM notes."""
    llm = _get_llm()
    structured_llm = llm.with_structured_output(InteractionSummary)

    prompt = INTERACTION_SUMMARY_PROMPT.format(
        interaction_context=form_state.model_dump_json()
    )
    summary: InteractionSummary = structured_llm.invoke(
        [
            SystemMessage(content=prompt),
            HumanMessage(content="Generate professional CRM notes for this interaction."),
        ]
    )

    updated_form = form_state.model_copy(update={"notes": summary.professional_notes})

    saved = False
    if interaction_id:
        parsed_id = uuid.UUID(interaction_id)
        result = interaction_service.update_interaction(
            db,
            parsed_id,
            InteractionUpdate(materials_shared=summary.professional_notes),
        )
        saved = result is not None

    return {
        "form": updated_form.model_dump(),
        "saved": saved,
        "interaction_id": interaction_id,
        "professional_notes": summary.professional_notes,
        "message": "Generated professional CRM notes for this interaction.",
    }
