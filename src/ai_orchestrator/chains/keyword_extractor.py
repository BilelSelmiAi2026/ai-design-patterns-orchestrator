from typing import Any

from ai_orchestrator.chains.base import ChainStep


class KeywordExtractor(ChainStep):
    """Extracts simple keywords from input text."""

    async def execute(self, value: Any) -> dict[str, Any]:
        """Extract keywords and preserve the original text."""

        if not isinstance(value, str):
            raise TypeError("KeywordExtractor expects a string.")

        cleaned_words = [
            word.strip(".,!?;:()[]{}\"'")
            for word in value.lower().split()
        ]

        keywords = [
            word
            for word in cleaned_words
            if len(word) >= 6
        ]

        unique_keywords = list(dict.fromkeys(keywords))[:5]

        return {
            "original_text": value,
            "keywords": unique_keywords,
        }
