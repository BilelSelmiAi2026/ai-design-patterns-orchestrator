from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Intent(StrEnum):
    """Supported request categories."""

    GENERAL = "general"
    TEXT_PROCESSING = "text_processing"
    CALCULATION = "calculation"
    TOOL_REQUIRED = "tool_required"


class UserRequest(BaseModel):
    """Raw input received from the user."""

    message: str = Field(
        description="The user's message.",
    )


class RouteDecision(BaseModel):
    """Result returned by the router."""

    intent: Intent
    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )
    reason: str = Field(min_length=1)


class ToolCall(BaseModel):
    """A request to execute a tool."""

    tool_name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class TraceEvent(BaseModel):
    """One visible step in the orchestration pipeline."""

    step: str = Field(min_length=1)
    component: str = Field(min_length=1)
    message: str = Field(min_length=1)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = Field(default_factory=dict)


class ReflectionResult(BaseModel):
    """Result of evaluating an AI response."""

    acceptable: bool
    score: float = Field(
        ge=0.0,
        le=1.0,
    )
    critique: str
    improved_response: str | None = None


class OrchestratorResponse(BaseModel):
    """Final result returned by the orchestrator."""

    answer: str
    intent: Intent
    improved_by_reflection: bool
    trace: list[TraceEvent] = Field(default_factory=list)
