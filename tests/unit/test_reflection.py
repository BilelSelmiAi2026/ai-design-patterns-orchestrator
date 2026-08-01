from ai_orchestrator.core.models import UserRequest
from ai_orchestrator.reflection.reflection import ReflectionEngine


def test_reflection_marks_short_answers_as_unacceptable() -> None:
    engine = ReflectionEngine()
    request = UserRequest(message="Tell me something")

    result = engine.evaluate(request, "Too short.")

    assert result.acceptable is False
    assert result.improved_response is not None


def test_reflection_accepts_long_answers() -> None:
    engine = ReflectionEngine()
    request = UserRequest(message="Tell me something")

    result = engine.evaluate(request, "This is a sufficiently long answer.")

    assert result.acceptable is True
    assert result.improved_response is None
