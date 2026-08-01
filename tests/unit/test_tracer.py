from ai_orchestrator.core.tracer import ExecutionTracer


def test_tracer_starts_empty() -> None:
    tracer = ExecutionTracer()

    assert tracer.get_events() == []


def test_tracer_records_event() -> None:
    tracer = ExecutionTracer()

    tracer.record(
        step="request_received",
        component="Orchestrator",
        message="A new request was received.",
    )

    events = tracer.get_events()

    assert len(events) == 1
    assert events[0].step == "request_received"
    assert events[0].component == "Orchestrator"
    assert events[0].message == "A new request was received."
    assert events[0].metadata == {}


def test_tracer_records_metadata() -> None:
    tracer = ExecutionTracer()

    tracer.record(
        step="request_routed",
        component="Router",
        message="The request was classified.",
        metadata={
            "intent": "calculation",
            "confidence": 0.95,
        },
    )

    event = tracer.get_events()[0]

    assert event.metadata["intent"] == "calculation"
    assert event.metadata["confidence"] == 0.95


def test_get_events_returns_copy() -> None:
    tracer = ExecutionTracer()

    tracer.record(
        step="request_received",
        component="Orchestrator",
        message="A new request was received.",
    )

    events = tracer.get_events()
    events.clear()

    assert len(tracer.get_events()) == 1


def test_tracer_clears_events() -> None:
    tracer = ExecutionTracer()

    tracer.record(
        step="request_received",
        component="Orchestrator",
        message="A new request was received.",
    )

    tracer.clear()

    assert tracer.get_events() == []
