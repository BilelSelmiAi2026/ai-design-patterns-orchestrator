from typing import Any

from ai_orchestrator.chains.base import ChainStep


class Summarizer(ChainStep):
    """Creates a simple summary from text-processing context."""

    async def execute(self, value: Any) -> dict[str, Any]:
        """Generate a short summary and preserve previous chain data."""

        if not isinstance(value, dict):
            raise TypeError("Summarizer expects a dictionary.")

        original_text = value.get("original_text")

        if not isinstance(original_text, str):
            raise TypeError("original_text must be a string.")

        sentences = [
            sentence.strip()
            for sentence in original_text.split(".")
            if sentence.strip()
        ]

        summary = ". ".join(sentences[:2])

        if summary and not summary.endswith("."):
            summary += "."

        return {
            **value,
            "summary": summary,
        }
