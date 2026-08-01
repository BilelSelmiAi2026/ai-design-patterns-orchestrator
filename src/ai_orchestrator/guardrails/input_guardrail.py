from ai_orchestrator.core.models import UserRequest
from ai_orchestrator.core.tracer import ExecutionTracer


class GuardrailViolationError(ValueError):
    """Raised when user input violates a guardrail rule."""


class InputGuardrail:
    """Validates and normalizes user input."""

    def __init__(
        self,
        tracer: ExecutionTracer,
        max_length: int = 5_000,
        blocked_terms: set[str] | None = None,
    ) -> None:
        self._tracer = tracer
        self._max_length = max_length
        self._blocked_terms = blocked_terms or set()

    async def validate(self, request: UserRequest) -> UserRequest:
        """Validate and normalize a user request."""

        normalized_message = request.message.strip()

        if not normalized_message:
            self._tracer.record(
                step="input_rejected",
                component=self.__class__.__name__,
                message="The input was empty.",
            )

            raise GuardrailViolationError("Input cannot be empty.")

        if len(normalized_message) > self._max_length:
            self._tracer.record(
                step="input_rejected",
                component=self.__class__.__name__,
                message="The input exceeded the maximum length.",
                metadata={
                    "input_length": len(normalized_message),
                    "maximum_length": self._max_length,
                },
            )

            raise GuardrailViolationError(
                f"Input cannot exceed {self._max_length} characters."
            )

        lowered_message = normalized_message.lower()

        for blocked_term in self._blocked_terms:
            if blocked_term.lower() in lowered_message:
                self._tracer.record(
                    step="input_rejected",
                    component=self.__class__.__name__,
                    message="A blocked term was detected.",
                    metadata={
                        "blocked_term": blocked_term,
                    },
                )

                raise GuardrailViolationError("The request violates the input policy.")

        safe_request = UserRequest(message=normalized_message)

        self._tracer.record(
            step="input_validated",
            component=self.__class__.__name__,
            message="The user input passed validation.",
            metadata={
                "input_length": len(normalized_message),
            },
        )

        return safe_request
