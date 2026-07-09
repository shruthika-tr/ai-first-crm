import uuid
from datetime import date, datetime, time

from sqlalchemy.orm import Session

from app.models.interaction import Interaction
from app.schemas.interaction import InteractionCreate, InteractionFormState, InteractionRead, InteractionUpdate


def _default_time() -> time:
    return datetime.now().time().replace(second=0, microsecond=0)


def interaction_to_read(interaction: Interaction) -> InteractionRead:
    return InteractionRead.model_validate(interaction)


def form_state_to_create(form: InteractionFormState) -> InteractionCreate:
    db_fields = form.to_db_fields()
    return InteractionCreate(
        hcp_name=db_fields.get("hcp_name") or "Unknown HCP",
        interaction_type=db_fields.get("interaction_type") or "In-person",
        interaction_date=db_fields.get("interaction_date") or date.today(),
        interaction_time=_default_time(),
        attendees=None,
        topics_discussed=db_fields.get("topics_discussed"),
        materials_shared=db_fields.get("materials_shared"),
        samples=db_fields.get("samples"),
        sentiment=db_fields.get("sentiment"),
        outcomes=db_fields.get("outcomes"),
        follow_up_actions=db_fields.get("follow_up_actions"),
    )


def create_interaction(db: Session, data: InteractionCreate) -> InteractionRead:
    interaction = Interaction(**data.model_dump())
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return interaction_to_read(interaction)


def create_from_form_state(db: Session, form: InteractionFormState) -> InteractionRead:
    return create_interaction(db, form_state_to_create(form))


def get_interaction(db: Session, interaction_id: uuid.UUID) -> Interaction | None:
    return db.query(Interaction).filter(Interaction.id == interaction_id).first()


def update_interaction(
    db: Session,
    interaction_id: uuid.UUID,
    data: InteractionUpdate,
) -> InteractionRead | None:
    interaction = get_interaction(db, interaction_id)
    if interaction is None:
        return None

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction_to_read(interaction)


def update_form_field(
    db: Session,
    interaction_id: uuid.UUID | None,
    form: InteractionFormState,
    field: str,
    value: str,
) -> tuple[InteractionFormState, InteractionRead | None]:
    field_map = {
        "hcp_name": "hcp_name",
        "interaction_date": "interaction_date",
        "summary": "outcomes",
        "products_discussed": "topics_discussed",
        "sentiment": "sentiment",
        "samples_requested": "samples",
        "follow_up_required": "follow_up_actions",
        "meeting_type": "interaction_type",
        "notes": "materials_shared",
    }

    form_field = field if field in InteractionFormState.model_fields else None
    if form_field is None:
        for key in field_map:
            if key.replace("_", " ") in field.lower() or key == field:
                form_field = key
                break

    if form_field is None or form_field not in InteractionFormState.model_fields:
        raise ValueError(f"Unknown field: {field}")

    setattr(form, form_field, value)

    saved: InteractionRead | None = None
    if interaction_id is not None:
        db_field = field_map.get(form_field)
        if db_field:
            update_data: dict = {db_field: value}
            if db_field == "interaction_date":
                update_data["interaction_date"] = date.fromisoformat(value)
            saved = update_interaction(db, interaction_id, InteractionUpdate(**update_data))

    return form, saved


def get_hcp_history(db: Session, hcp_name: str, limit: int = 10) -> list[InteractionRead]:
    interactions = (
        db.query(Interaction)
        .filter(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
        .order_by(Interaction.interaction_date.desc(), Interaction.created_at.desc())
        .limit(limit)
        .all()
    )
    return [interaction_to_read(i) for i in interactions]
