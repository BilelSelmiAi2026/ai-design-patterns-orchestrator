from typing import Any

from ai_orchestrator.chains.base import ChainStep
from ai_orchestrator.core.tracer import ExecutionTracer


class SequentialChain:
    """Executes multiple processing steps in sequence."""

    def __init__(
        self,
        steps: list[ChainStep],
        tracer: ExecutionTracer,
    ) -> None:
        self._steps = steps
        self._tracer = tracer

    async def execute(self, initial_value: Any) -> Any:
        """Execute every chain step in order."""

        current_value = initial_value

        for index, step in enumerate(self._steps, start=1):
            step_name = step.__class__.__name__

            self._tracer.record(
                step="chain_step_started",
                component=step_name,
                message=f"Started chain step {index}.",
                metadata={
                    "step_number": index,
                },
            )

            current_value = await step.execute(current_value)

            self._tracer.record(
                step="chain_step_completed",
                component=step_name,
                message=f"Completed chain step {index}.",
                metadata={
                    "step_number": index,
                },
            )

        return current_value
