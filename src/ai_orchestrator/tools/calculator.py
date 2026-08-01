import ast
import re


def normalize_calculation_expression(message: str) -> str:
    lower = message.lower()
    substitutions = {
        "multiplied by": "*",
        "times": "*",
        "x": "*",
        "divided by": "/",
        "over": "/",
        "plus": "+",
        "minus": "-",
        "calculate": "",
        "what is": "",
        "what's": "",
        "compute": "",
        "equals": "=",
    }

    for source, replacement in substitutions.items():
        lower = lower.replace(source, replacement)

    return re.sub(r"[^0-9+\-*/(). ]+", "", lower).strip()


def evaluate_expression(expression: str) -> float | int:
    node = ast.parse(expression, mode="eval")
    _validate_expression(node)
    result = eval(compile(node, "<expression>", "eval"), {"__builtins__": {}}, {})

    if not isinstance(result, (int, float)):
        raise ValueError("Expression did not evaluate to a numeric result.")

    return result


def _validate_expression(node: ast.AST) -> None:
    allowed_nodes = (
        ast.Expression,
        ast.BinOp,
        ast.UnaryOp,
        ast.Constant,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div,
        ast.Mod,
        ast.Pow,
        ast.USub,
        ast.UAdd,
        ast.Load,
    )

    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            raise ValueError("Function calls are not allowed in expressions.")
        if isinstance(child, ast.Name):
            raise ValueError("Named expressions are not allowed.")
        if not isinstance(child, allowed_nodes):
            raise ValueError(f"Unsupported expression element: {type(child).__name__}")
        if isinstance(child, ast.Constant) and not isinstance(child.value, (int, float)):
            raise ValueError("Only numeric values are allowed.")
