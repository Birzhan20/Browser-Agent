"""Main module - CLI entry point."""

import os
import sys
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from typing import Dict, Any

load_dotenv()

from .agent.core import BrowserAgent


console = Console()


def print_header() -> None:
    """Prints application header."""
    console.print(Panel.fit(
        "[bold blue]🤖 Browser AI Agent[/bold blue]\n"
        "[dim]Autonomous browser automation with Claude[/dim]",
        border_style="blue"
    ))
    console.print()


def print_thinking(text: str) -> None:
    """Prints agent reasoning."""
    if text.strip():
        console.print(f"[bold green]● Assistant:[/bold green] {text}")
        console.print()


def print_action(name: str, inputs: Dict[str, Any], result: Dict[str, Any]) -> None:
    """Prints executed action info."""
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("", style="yellow")
    table.add_column("")

    console.print(f"[bold yellow]▶ Using tool:[/bold yellow] [cyan]{name}[/cyan]")

    if inputs:
        inputs_str = ", ".join(f'{k}="{v}"' if isinstance(v, str) else f'{k}={v}' 
                               for k, v in inputs.items())
        console.print(f"  [dim]Input:[/dim] {{{inputs_str}}}")

    if result.get("success", True):
        msg = result.get("message", "Done")
        console.print(f"  [green]Result:[/green] {msg}")
    else:
        msg = result.get("message", "Failed")
        console.print(f"  [red]Result:[/red] {msg}")

    if "elements" in result:
        console.print(f"  [dim]Found elements on page[/dim]")

    console.print()


def print_result(result: str, success: bool = True) -> None:
    """Prints final result."""
    if success:
        console.print(Panel(
            f"[bold green]✅ Выполнено:[/bold green]\n{result}",
            border_style="green",
            title="Task Complete"
        ))
    else:
        console.print(Panel(
            f"[bold red]❌ Ошибка:[/bold red]\n{result}",
            border_style="red",
            title="Task Failed"
        ))


def run_interactive() -> None:
    """Runs interactive CLI mode."""
    print_header()

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        console.print("[red]Error: ANTHROPIC_API_KEY not found in environment[/red]")
        console.print("[dim]Please copy .env.example to .env and add your API key[/dim]")
        sys.exit(1)

    console.print("[dim]Type your task and press Enter. Type 'quit' to exit.[/dim]")
    console.print()

    while True:
        try:
            console.print("[bold blue]You:[/bold blue] ", end="")
            task = input().strip()

            if not task:
                continue
            if task.lower() in ("quit", "exit", "q"):
                console.print("[dim]Goodbye![/dim]")
                break

            console.print()
            console.print("[dim]Starting browser...[/dim]")
            console.print()

            agent = BrowserAgent(
                api_key=api_key,
                headless=False,
                on_action=print_action,
                on_thinking=print_thinking
            )

            result = agent.run(task)
            print_result(result)
            console.print()

        except KeyboardInterrupt:
            console.print("\n[dim]Interrupted. Goodbye![/dim]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            console.print()


def main() -> None:
    """Main entry point."""
    run_interactive()


if __name__ == "__main__":
    main()
