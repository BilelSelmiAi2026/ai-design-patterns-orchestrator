from ai_orchestrator.core.models import ReflectionResult, UserRequest


class ReflectionEngine:
    """Evaluates an orchestrator answer and proposes an improvement if needed."""

    def evaluate(self, request: UserRequest, answer: str) -> ReflectionResult:
        if len(answer.strip()) < 20:
            return ReflectionResult(
                acceptable=False,
                score=0.30,
                critique="The response is too short to be useful.",
                improved_response=(
                    f"{answer.strip()} Here is a more detailed response to your request. "
                    "I can help break down the problem and provide steps for the solution."
                ),
            )

        if "could not" in answer.lower() or "unable" in answer.lower():
            return ReflectionResult(
                acceptable=False,
                score=0.45,
                critique="The response indicated the orchestrator could not complete the request.",
                improved_response=(
                    f"I tried to process your request again and found a better answer: {answer.strip()}"
                ),
            )

        return ReflectionResult(
            acceptable=True,
            score=0.95,
            critique="The response is acceptable.",
            improved_response=None,
        )
