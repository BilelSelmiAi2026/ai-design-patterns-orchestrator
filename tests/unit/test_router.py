import pytest

from ai_orchestrator.core.models import Intent, UserRequest
from ai_orchestrator.core.tracer import ExecutionTracer
from ai_orchestrator.routing.router import RuleBasedRouter


@pytest.mark.asyncio
async def test_router_classifies_text_processing_request() -> None:
    tracer = ExecutionTracer()
    router = RuleBasedRouter(tracer=tracer)

    request = UserRequest(message="Summarize this article and extract keywords.")

    decision = await router.route(request)

    assert decision.intent == Intent.TEXT_PROCESSING
    assert decision.confidence == 0.95


@pytest.mark.asyncio
async def test_router_classifies_calculation_request() -> None:
    tracer = ExecutionTracer()
    router = RuleBasedRouter(tracer=tracer)

    request = UserRequest(message="Calculate 12 multiplied by 4.")

    decision = await router.route(request)

    assert decision.intent == Intent.CALCULATION
    assert decision.reason == "Calculation keyword detected."


@pytest.mark.asyncio
async def test_router_classifies_tool_request() -> None:
    tracer = ExecutionTracer()
    router = RuleBasedRouter(tracer=tracer)

    request = UserRequest(message="Give me the word count of this sentence.")

    decision = await router.route(request)

    assert decision.intent == Intent.TOOL_REQUIRED
    assert decision.confidence == 0.90


@pytest.mark.asyncio
async def test_router_uses_general_as_fallback() -> None:
    tracer = ExecutionTracer()
    router = RuleBasedRouter(tracer=tracer)

    request = UserRequest(message="Tell me something interesting.")

    decision = await router.route(request)

    assert decision.intent == Intent.GENERAL
    assert decision.confidence == 0.60


@pytest.mark.asyncio
async def test_router_records_trace_event() -> None:
    tracer = ExecutionTracer()
    router = RuleBasedRouter(tracer=tracer)

    request = UserRequest(message="Summarize this document.")

    await router.route(request)

    events = tracer.get_events()

    assert len(events) == 1
    assert events[0].step == "request_routed"
    assert events[0].component == "RuleBasedRouter"
    assert events[0].metadata["intent"] == "text_processing"
