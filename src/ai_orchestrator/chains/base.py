from abc import ABC, abstractmethod
from typing import Any


class ChainStep(ABC):
    """Base interface for one step in a sequential chain."""

    @abstractmethod
    async def execute(self, value: Any) -> Any:
        """Process the input value and return the next value."""
