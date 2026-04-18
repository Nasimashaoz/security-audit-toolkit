"""
CLI display helpers using Rich.
"""

from rich.console import Console
from rich.panel import Panel

console = Console()

RISK_COLORS = {
    "CRITICAL": "red",
    "HIGH": "orange3",
    "MEDIUM": "yellow",
    "LOW": "green"
}


def print_header(version: str):
    """Print the toolkit header."""
    console.print(Panel(f"[bold cyan]🔒 Security Audit Toolkit v{version}[/bold cyan]"))


def print_item(index: int, item: dict):
    """Print an individual audit item."""
    risk = item.get("risk", "MEDIUM")
    color = RISK_COLORS.get(risk, "white")
    console.print(f"[bold][{index}] {item['id']} - {item['title']}[/bold]")
    console.print(f"    Risk: [{color}]{risk}[/{color}]")
    console.print(f"    [dim]{item.get('description', '')}[/dim]")


def print_summary(passed: int, failed: int, skipped: int, score: float):
    """Print the final audit summary."""
    console.print(Panel("[bold]Audit Summary[/bold]", style="cyan"))
    console.print(f"  [green]Passed :[/green] {passed}")
    console.print(f"  [red]Failed :[/red] {failed}")
    console.print(f"  [yellow]Skipped:[/yellow] {skipped}")
    console.print(f"  [bold]Score  : {score}%[/bold]")
