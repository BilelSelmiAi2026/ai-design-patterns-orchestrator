from typing import Any

from ai_orchestrator.core.models import TraceEvent


class ExecutionTracer:
    """Records visible execution events produced by the orchestration pipeline."""

    def __init__(self) -> None:
        self._events: list[TraceEvent] = []

    def record(
        self,
        step: str,
        component: str,
        message: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Create and store a new trace event."""

        event = TraceEvent(
            step=step,
            component=component,
            message=message,
            metadata=metadata or {},
        )

        self._events.append(event)

    def get_events(self) -> list[TraceEvent]:
        """Return a copy of all recorded events."""

        return self._events.copy()

    def clear(self) -> None:
        """Remove all recorded events."""

        self._events.clear()
