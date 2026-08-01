from __future__ import annotations

from ai_orchestrator.chains import KeywordExtractor, SequentialChain, Summarizer
from ai_orchestrator.core.models import (
    Intent,
    OrchestratorResponse,
    ReflectionResult,
    RouteDecision,
    UserRequest,
)
from ai_orchestrator.core.tracer import ExecutionTracer
from ai_orchestrator.guardrails.input_guardrail import (
    GuardrailViolationError,
    InputGuardrail,
)
from ai_orchestrator.reflection.reflection import ReflectionEngine
from ai_orchestrator.routing.router import RuleBasedRouter
from ai_orchestrator.tools.calculator import (
    evaluate_expression,
    normalize_calculation_expression,
)


class Orchestrator:
    """Coordinates request processing across guardrails, routing, and workflows."""

    def __init__(
        self,
        tracer: ExecutionTracer | None = None,
        guardrail: InputGuardrail | None = None,
        router: RuleBasedRouter | None = None,
        reflection_engine: ReflectionEngine | None = None,
    ) -> None:
        self._tracer = tracer or ExecutionTracer()
        self._guardrail = guardrail or InputGuardrail(tracer=self._tracer)
        self._router = router or RuleBasedRouter(tracer=self._tracer)
        self._reflection_engine = reflection_engine or ReflectionEngine()

    async def process(self, message: str) -> OrchestratorResponse:
        request = UserRequest(message=message)

        validated_request = await self._guardrail.validate(request)
        routing_decision = await self._router.route(validated_request)

        answer = await self._execute_intent(validated_request, routing_decision)

        reflection = self._reflection_engine.evaluate(validated_request, answer)
        improved_answer = reflection.improved_response or answer

        if reflection.improved_response:
            self._tracer.record(
                step="response_improved",
                component=self.__class__.__name__,
                message="The response was improved by reflection.",
                metadata={
                    "score": reflection.score,
                },
            )

        self._tracer.record(
            step="response_created",
            component=self.__class__.__name__,
            message="The final orchestrator response was created.",
            metadata={
                "intent": routing_decision.intent.value,
                "improved_by_reflection": reflection.improved_response is not None,
            },
        )

        return OrchestratorResponse(
            answer=improved_answer,
            intent=routing_decision.intent,
            improved_by_reflection=reflection.improved_response is not None,
            trace=self._tracer.get_events(),
        )

    async def _execute_intent(
        self,
        request: UserRequest,
        decision: RouteDecision,
    ) -> str:
        if decision.intent == Intent.TEXT_PROCESSING:
            return await self._run_text_processing(request.message)

        if decision.intent == Intent.CALCULATION:
            return self._run_calculation(request.message)

        if decision.intent == Intent.TOOL_REQUIRED:
            return self._run_tool_flow(request.message)

        return self._run_general_flow(request.message)

    async def _run_text_processing(self, message: str) -> str:
        chain = SequentialChain(
            steps=[KeywordExtractor(), Summarizer()],
            tracer=self._tracer,
        )

        result = await chain.execute(message)

        keywords = ", ".join(result["keywords"])
        summary = result["summary"]

        return (
            f"Summary: {summary}\n"
            f"Extracted keywords: {keywords}"
        )

    def _run_calculation(self, message: str) -> str:
        expression = normalize_calculation_expression(message)

        if not expression:
            return (
                "I detected a calculation request, but I could not extract a safe "
                "expression from the input."
            )

        try:
            value = evaluate_expression(expression)

            return f"The result is {value}."
        except ValueError as error:
            return f"Unable to calculate the expression: {error}"

    def _run_tool_flow(self, message: str) -> str:
        normalized = message.lower()

        if "word count" in normalized or "count words" in normalized:
            count = len([token for token in normalized.split() if token.isalpha()])
            return f"Word count: {count}."

        return (
            "This request requires a specialized tool. "
            "At the moment, the orchestrator can compute word count requests."
        )

    def _run_general_flow(self, message: str) -> str:
        return (
            "I understand your request. "
            "If you want help with text processing or calculations, please ask specifically."
        )
