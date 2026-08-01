from ai_orchestrator.tools.calculator import evaluate_expression, normalize_calculation_expression


def test_normalize_calculation_expression_replaces_keywords() -> None:
    expression = normalize_calculation_expression("Calculate 8 multiplied by 7.")

    assert expression == "8 * 7."


def test_evaluate_expression_returns_numeric_result() -> None:
    result = evaluate_expression("8*7")

    assert result == 56


def test_evaluate_expression_rejects_invalid_calls() -> None:
    try:
        evaluate_expression("__import__('os').system('echo hi')")
    except ValueError as exc:
        assert "Function calls are not allowed" in str(exc)
    else:
        raise AssertionError("Expected ValueError for invalid expression")
