from ai_orchestrator.core.models import (
    Intent,
    RouteDecision,
    UserRequest,
)
from ai_orchestrator.core.tracer import ExecutionTracer


class RuleBasedRouter:
    """Classifies user requests using deterministic keyword rules."""

    def __init__(self, tracer: ExecutionTracer) -> None:
        self._tracer = tracer

    async def route(self, request: UserRequest) -> RouteDecision:
        """Classify the request and return a routing decision."""

        message = request.message.lower()

        if any(
            keyword in message
            for keyword in (
                "summarize",
                "summary",
                "extract keywords",
                "keywords",
            )
        ):
            decision = RouteDecision(
                intent=Intent.TEXT_PROCESSING,
                confidence=0.95,
                reason="Text-processing keyword detected.",
            )

        elif self._is_long_text_processing_candidate(message):
            decision = RouteDecision(
                intent=Intent.TEXT_PROCESSING,
                confidence=0.75,
                reason="Long prose input detected; assuming text processing.",
            )

        elif any(
            keyword in message
            for keyword in (
                "calculate",
                "multiplied",
                "multiply",
                "divided",
                "divide",
                "plus",
                "minus",
            )
        ):
            decision = RouteDecision(
                intent=Intent.CALCULATION,
                confidence=0.95,
                reason="Calculation keyword detected.",
            )

        elif any(
            keyword in message
            for keyword in (
                "word count",
                "count words",
                "use a tool",
            )
        ):
            decision = RouteDecision(
                intent=Intent.TOOL_REQUIRED,
                confidence=0.90,
                reason="Tool-related keyword detected.",
            )

        else:
            decision = RouteDecision(
                intent=Intent.GENERAL,
                confidence=0.60,
                reason="No specialized keyword detected.",
            )

    
        self._tracer.record(
            step="request_routed",
            component=self.__class__.__name__,
            message=f"Request classified as {decision.intent.value}.",
            metadata={
                "intent": decision.intent.value,
                "confidence": decision.confidence,
                "reason": decision.reason,
            },
        )

        return decision

    def _is_long_text_processing_candidate(self, message: str) -> bool:
        if len(message) < 60:
            return False

        sentence_count = sum(
            1
            for separator in (".", "?", "!")
            for sentence in message.split(separator)
            if sentence.strip()
        )

        return sentence_count >= 2
