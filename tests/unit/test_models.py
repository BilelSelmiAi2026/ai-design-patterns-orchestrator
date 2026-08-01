from datetime import datetime, timezone

from ai_orchestrator.core.models import (
    Intent,
    OrchestratorResponse,
    RouteDecision,
    TraceEvent,
    UserRequest,
)


def test_user_request_stores_message() -> None:
    request = UserRequest(message="Hello")

    assert request.message == "Hello"


def test_route_decision_fields_are_valid() -> None:
    decision = RouteDecision(
        intent=Intent.GENERAL,
        confidence=0.75,
        reason="No special keywords detected.",
    )

    assert decision.intent == Intent.GENERAL
    assert 0.0 <= decision.confidence <= 1.0


def test_trace_event_includes_timestamp() -> None:
    event = TraceEvent(
        step="test_step",
        component="Tracer",
        message="A trace event.",
    )

    assert isinstance(event.timestamp, datetime)
    assert event.timestamp.tzinfo == timezone.utc


def test_orchestrator_response_tracks_trace() -> None:
    response = OrchestratorResponse(
        answer="Hello",
        intent=Intent.GENERAL,
        improved_by_reflection=False,
        trace=[
            TraceEvent(
                step="request_received",
                component="Orchestrator",
                message="Request received.",
            )
        ],
    )

    assert response.answer == "Hello"
    assert response.trace[0].component == "Orchestrator"
