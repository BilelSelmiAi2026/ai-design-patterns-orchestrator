import asyncio

import click

from ai_orchestrator.core.orchestrator import Orchestrator


@click.group()
def main() -> None:
    """AI Design Patterns Orchestrator CLI."""


@main.command()
@click.argument("message")
def ask(message: str) -> None:
    """Process a user request."""

    orchestrator = Orchestrator()
    response = asyncio.run(orchestrator.process(message))

    click.echo(response.answer)


if __name__ == "__main__":
    main()
