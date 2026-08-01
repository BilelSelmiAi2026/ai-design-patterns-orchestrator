import pytest

from ai_orchestrator.core.models import UserRequest
from ai_orchestrator.core.tracer import ExecutionTracer
from ai_orchestrator.guardrails.input_guardrail import (
    GuardrailViolationError,
    InputGuardrail,
)


@pytest.mark.asyncio
async def test_guardrail_accepts_valid_input() -> None:
    tracer = ExecutionTracer()
    guardrail = InputGuardrail(tracer=tracer)

    request = UserRequest(message="Summarize this document.")

    result = await guardrail.validate(request)

    assert result.message == "Summarize this document."

    events = tracer.get_events()

    assert len(events) == 1
    assert events[0].step == "input_validated"


@pytest.mark.asyncio
async def test_guardrail_removes_surrounding_spaces() -> None:
    tracer = ExecutionTracer()
    guardrail = InputGuardrail(tracer=tracer)

    request = UserRequest(message="   Calculate 10 * 5.   ")

    result = await guardrail.validate(request)

    assert result.message == "Calculate 10 * 5."


@pytest.mark.asyncio
async def test_guardrail_rejects_empty_input() -> None:
    tracer = ExecutionTracer()
    guardrail = InputGuardrail(tracer=tracer)

    request = UserRequest(message="   ")

    with pytest.raises(
        GuardrailViolationError,
        match="Input cannot be empty",
    ):
        await guardrail.validate(request)

    event = tracer.get_events()[0]

    assert event.step == "input_rejected"
    assert event.message == "The input was empty."


@pytest.mark.asyncio
async def test_guardrail_rejects_long_input() -> None:
    tracer = ExecutionTracer()
    guardrail = InputGuardrail(
        tracer=tracer,
        max_length=10,
    )

    request = UserRequest(message="This message is too long.")

    with pytest.raises(
        GuardrailViolationError,
        match="Input cannot exceed 10 characters",
    ):
        await guardrail.validate(request)

    event = tracer.get_events()[0]

    assert event.step == "input_rejected"
    assert event.metadata["maximum_length"] == 10


@pytest.mark.asyncio
async def test_guardrail_rejects_blocked_term() -> None:
    tracer = ExecutionTracer()
    guardrail = InputGuardrail(
        tracer=tracer,
        blocked_terms={"blocked phrase"},
    )

    request = UserRequest(message="This message contains a blocked phrase.")

    with pytest.raises(
        GuardrailViolationError,
        match="violates the input policy",
    ):
        await guardrail.validate(request)

    event = tracer.get_events()[0]

    assert event.step == "input_rejected"
    assert event.metadata["blocked_term"] == "blocked phrase"
