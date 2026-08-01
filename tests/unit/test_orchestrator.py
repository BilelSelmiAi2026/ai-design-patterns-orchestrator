import pytest

from ai_orchestrator.core.models import Intent
from ai_orchestrator.core.orchestrator import Orchestrator
from ai_orchestrator.core.tracer import ExecutionTracer
from ai_orchestrator.guardrails.input_guardrail import GuardrailViolationError


@pytest.mark.asyncio
async def test_orchestrator_processes_text_processing_requests() -> None:
    tracer = ExecutionTracer()
    orchestrator = Orchestrator(tracer=tracer)

    response = await orchestrator.process(
        "Summarize this document and extract keywords from the text."
    )

    assert response.intent == Intent.TEXT_PROCESSING
    assert "Summary:" in response.answer
    assert response.improved_by_reflection is False
    assert any(event.step == "input_validated" for event in response.trace)


@pytest.mark.asyncio
async def test_orchestrator_processes_calculation_requests() -> None:
    orchestrator = Orchestrator()

    response = await orchestrator.process("Calculate 12 multiplied by 4.")

    assert response.intent == Intent.CALCULATION
    assert "The result is 48" in response.answer


@pytest.mark.asyncio
async def test_orchestrator_processes_tool_requests() -> None:
    orchestrator = Orchestrator()

    response = await orchestrator.process("Give me the word count of this sentence.")

    assert response.intent == Intent.TOOL_REQUIRED
    assert "Word count:" in response.answer


@pytest.mark.asyncio
async def test_orchestrator_handles_general_requests() -> None:
    orchestrator = Orchestrator()

    response = await orchestrator.process("Tell me something interesting.")

    assert response.intent == Intent.GENERAL
    assert "I understand your request" in response.answer


@pytest.mark.asyncio
async def test_orchestrator_rejects_empty_input() -> None:
    orchestrator = Orchestrator()

    with pytest.raises(GuardrailViolationError):
        await orchestrator.process("   ")
