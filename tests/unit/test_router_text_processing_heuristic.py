import pytest

from ai_orchestrator.core.models import Intent, UserRequest
from ai_orchestrator.core.tracer import ExecutionTracer
from ai_orchestrator.routing.router import RuleBasedRouter


@pytest.mark.asyncio
async def test_router_routes_long_prose_to_text_processing() -> None:
    tracer = ExecutionTracer()
    router = RuleBasedRouter(tracer=tracer)

    request = UserRequest(
        message=(
            "Python is a popular language for AI development. "
            "It supports async programming and has a large ecosystem of libraries."
        )
    )

    decision = await router.route(request)

    assert decision.intent == Intent.TEXT_PROCESSING
    assert decision.confidence == 0.75
    assert decision.reason == "Long prose input detected; assuming text processing."
