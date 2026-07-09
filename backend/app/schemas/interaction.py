import uuid
from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field


class InteractionBase(BaseModel):
    hcp_name: str
    interaction_type: str
    interaction_date: date
    interaction_time: time
    attendees: str | None = None
    topics_discussed: str | None = None
    materials_shared: str | None = None
    samples: str | None = None
    sentiment: str | None = None
    outcomes: str | None = None
    follow_up_actions: str | None = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_name: str | None = None
    interaction_type: str | None = None
    interaction_date: date | None = None
    interaction_time: time | None = None
    attendees: str | None = None
    topics_discussed: str | None = None
    materials_shared: str | None = None
    samples: str | None = None
    sentiment: str | None = None
    outcomes: str | None = None
    follow_up_actions: str | None = None


class InteractionRead(InteractionBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class InteractionFormState(BaseModel):
    """React-facing form fields mapped from interaction data."""

    hcp_name: str | None = None
    interaction_date: str | None = None
    summary: str | None = None
    products_discussed: str | None = None
    sentiment: str | None = None
    samples_requested: str | None = None
    follow_up_required: str | None = None
    meeting_type: str | None = None
    notes: str | None = None
    interaction_id: str | None = None

    @classmethod
    def from_interaction(cls, interaction: InteractionRead | None) -> "InteractionFormState":
        if interaction is None:
            return cls()
        return cls(
            hcp_name=interaction.hcp_name,
            interaction_date=interaction.interaction_date.isoformat(),
            summary=interaction.outcomes,
            products_discussed=interaction.topics_discussed,
            sentiment=interaction.sentiment,
            samples_requested=interaction.samples,
            follow_up_required=interaction.follow_up_actions,
            meeting_type=interaction.interaction_type,
            notes=interaction.materials_shared,
            interaction_id=str(interaction.id),
        )

    def to_db_fields(self) -> dict:
        from datetime import date as date_type

        payload: dict = {}
        if self.hcp_name is not None:
            payload["hcp_name"] = self.hcp_name
        if self.meeting_type is not None:
            payload["interaction_type"] = self.meeting_type
        if self.interaction_date is not None:
            payload["interaction_date"] = date_type.fromisoformat(self.interaction_date)
        if self.products_discussed is not None:
            payload["topics_discussed"] = self.products_discussed
        if self.samples_requested is not None:
            payload["samples"] = self.samples_requested
        if self.sentiment is not None:
            payload["sentiment"] = self.sentiment
        if self.follow_up_required is not None:
            payload["follow_up_actions"] = self.follow_up_required
        if self.summary is not None:
            payload["outcomes"] = self.summary
        if self.notes is not None:
            payload["materials_shared"] = self.notes
        return payload


class ExtractedInteraction(BaseModel):
    """Structured extraction from natural language."""

    hcp_name: str | None = None
    interaction_date: str | None = Field(
        default=None,
        description="ISO date YYYY-MM-DD. Resolve relative dates like 'yesterday'.",
    )
    summary: str | None = None
    products_discussed: str | None = None
    sentiment: str | None = Field(
        default=None,
        description="Positive, Neutral, or Negative",
    )
    samples_requested: str | None = None
    follow_up_required: str | None = None
    meeting_type: str | None = Field(
        default=None,
        description="In-person, Virtual, Phone, or Conference",
    )
    notes: str | None = None


class FieldEdit(BaseModel):
    """Parsed field update from natural language."""

    field: str = Field(description="Form field key to update")
    value: str = Field(description="New value for the field")


class NextBestAction(BaseModel):
    action: str
    rationale: str
    priority: str = Field(description="High, Medium, or Low")


class InteractionSummary(BaseModel):
    professional_notes: str
