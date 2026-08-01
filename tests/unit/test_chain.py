import pytest

from ai_orchestrator.chains.keyword_extractor import KeywordExtractor
from ai_orchestrator.chains.sequential_chain import SequentialChain
from ai_orchestrator.chains.summarizer import Summarizer
from ai_orchestrator.core.tracer import ExecutionTracer


@pytest.mark.asyncio
async def test_keyword_extractor_returns_keywords() -> None:
    extractor = KeywordExtractor()

    result = await extractor.execute(
        "Python orchestration frameworks improve modular software design."
    )

    assert result["original_text"].startswith("Python orchestration")
    assert "python" in result["keywords"]
    assert "orchestration" in result["keywords"]


@pytest.mark.asyncio
async def test_summarizer_adds_summary() -> None:
    summarizer = Summarizer()

    result = await summarizer.execute(
        {
            "original_text": (
                "Python is useful for AI systems. "
                "It supports asynchronous programming. "
                "It also has many libraries."
            ),
            "keywords": ["python", "systems"],
        }
    )

    assert result["summary"] == (
        "Python is useful for AI systems. "
        "It supports asynchronous programming."
    )

    assert result["keywords"] == ["python", "systems"]


@pytest.mark.asyncio
async def test_chain_executes_steps_in_order() -> None:
    tracer = ExecutionTracer()

    chain = SequentialChain(
        steps=[
            KeywordExtractor(),
            Summarizer(),
        ],
        tracer=tracer,
    )

    result = await chain.execute(
        "AI orchestration connects independent components. "
        "It improves maintainability and testing."
    )

    assert "keywords" in result
    assert "summary" in result

    events = tracer.get_events()

    assert len(events) == 4
    assert events[0].component == "KeywordExtractor"
    assert events[1].component == "KeywordExtractor"
    assert events[2].component == "Summarizer"
    assert events[3].component == "Summarizer"


@pytest.mark.asyncio
async def test_keyword_extractor_rejects_non_string_input() -> None:
    extractor = KeywordExtractor()

    with pytest.raises(
        TypeError,
        match="expects a string",
    ):
        await extractor.execute(123)


@pytest.mark.asyncio
async def test_summarizer_rejects_invalid_input() -> None:
    summarizer = Summarizer()

    with pytest.raises(
        TypeError,
        match="expects a dictionary",
    ):
        await summarizer.execute("Invalid input")
