"""Command-line interface for StackIngest."""

import asyncio
import os
from pathlib import Path
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from stackingest.parser import parse_thread_async
from stackingest.config import DEFAULT_OUTPUT_FILE

console = Console()


@click.command()
@click.argument("url", type=str)
@click.option(
    "--output",
    "-o",
    default=None,
    help="Output file path (default: stackoverflow_digest.md). Use '-' for stdout.",
)
@click.option(
    "--max-answers",
    "-a",
    default=10,
    help="Maximum number of answers to include (default: 10)",
)
@click.option(
    "--include-comments",
    is_flag=True,
    default=False,
    help="Include comments in the output",
)
@click.option(
    "--min-score",
    "-s",
    default=0,
    help="Minimum answer score to include (default: 0)",
)
@click.option(
    "--format",
    type=click.Choice(["markdown", "plain", "structured"]),
    default="markdown",
    help="Output format",
)
@click.option(
    "--api-key",
    envvar="STACKOVERFLOW_API_KEY",
    default=None,
    help="Stack Exchange API key for higher rate limits",
)
def main(url, output, max_answers, include_comments, min_score, format, api_key):
    """Parse a Stack Overflow thread into LLM-friendly format.
    
    URL should be a Stack Overflow question URL like:
    https://stackoverflow.com/questions/12345678/question-title
    
    Examples:
    
        stackingest https://stackoverflow.com/questions/11227809/
        
        stackingest https://stackoverflow.com/q/11227809 -a 5 -s 10
        
        stackingest https://stackoverflow.com/q/11227809 --include-comments -o my_digest.md
    """
    
    async def _run():
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            task = progress.add_task("Parsing Stack Overflow thread...", total=None)
            
            result = await parse_thread_async(
                url,
                max_answers=max_answers,
                include_comments=include_comments,
                min_score=min_score,
                output_format=format,
                api_key=api_key
            )
            
            progress.update(task, completed=True)
        
        return result
    
    try:
        summary, content, metadata = asyncio.run(_run())
        
        # Prepare output
        full_output = f"{summary}\n\n{content}"
        
        # Write output
        if output == "-":
            click.echo(full_output)
        else:
            output_file = Path(output or DEFAULT_OUTPUT_FILE)
            output_file.write_text(full_output, encoding="utf-8")
            console.print(f"[green]✓[/green] Output written to: {output_file}")
            console.print(f"\n[bold]Summary:[/bold]")
            console.print(f"Question: {metadata['title']}")
            console.print(f"Answers: {metadata['answer_count']}")
            console.print(f"Token estimate: {metadata['token_count']:,}")
            if metadata['tags']:
                console.print(f"Tags: {', '.join(metadata['tags'])}")
    
    except Exception as e:
        console.print(f"[red]Error:[/red] {e}")
        raise click.Abort()


if __name__ == "__main__":
    main()