# AI Design Patterns Orchestrator

A small Python framework demonstrating AI orchestration design patterns.

## Features

- Input guardrails with validation and blocked-term detection
- Rule-based request routing for text-processing, calculations, tool requests, and general queries
- Sequential processing chains for keyword extraction and summarization
- Traceable execution events for observability
- Simple reflection engine to improve or validate responses
- Command-line interface via `ai-orchestrator`

## Usage

Install the package in editable mode:

```bash
python3 -m pip install -e .
```

Run the CLI:

```bash
ai-orchestrator ask "Summarize this document."
```

Or use the orchestrator from Python:

```python
from ai_orchestrator.core import Orchestrator

orchestrator = Orchestrator()
response = await orchestrator.process("Calculate 12 multiplied by 4.")
print(response.answer)
```

## Testing

Run the unit tests with pytest:

```bash
python3 -m pytest tests/unit
```
