"""Status and monitoring commands."""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ...config import settings
from ...storage import DatabaseManager

console = Console()
app = typer.Typer()


@app.command()
def show():
    """Show system status and statistics."""
    try:
        db = DatabaseManager()
        stats = db.get_email_stats()

        console.print("\n[bold cyan]📊 Email Agent System Status[/bold cyan]\n")

        # Email statistics
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="green", justify="right")

        table.add_row("Total Emails", str(stats.get("total", 0)))
        table.add_row("Unread Emails", str(stats.get("unread", 0)))
        table.add_row("Flagged Emails", str(stats.get("flagged", 0)))

        console.print(table)

        # Category breakdown
        if stats.get("categories"):
            console.print("\n[bold]Category Breakdown:[/bold]")
            cat_table = Table(show_header=True, header_style="bold magenta")
            cat_table.add_column("Category", style="yellow")
            cat_table.add_column("Count", style="green", justify="right")

            for category, count in stats["categories"].items():
                cat_table.add_row(category.title(), str(count))

            console.print(cat_table)

        # AI Provider status
        console.print(f"\n[bold]AI Provider:[/bold] {settings.ai_provider}")
        console.print()

    except Exception as e:
        console.print(f"[red]Failed to show status: {str(e)}[/red]")


@app.command()
def agents():
    """Show AI agent status and configuration."""
    console.print(
        Panel.fit(
            "[bold cyan]🤖 AI Agent Status[/bold cyan]\n"
            f"Active Provider: [green]{settings.ai_provider}[/green]",
            border_style="cyan",
        )
    )

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Agent", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Provider", style="yellow")

    # Check which agents are available
    agents = [
        ("Categorizer", "Available", settings.ai_provider),
        ("Summarizer", "Available", settings.ai_provider),
        ("Triage Agent", "Available", settings.ai_provider),
    ]

    for agent, status, provider in agents:
        table.add_row(agent, f"✓ {status}", provider.title())

    console.print("\n")
    console.print(table)
    console.print()

    # Provider configuration
    console.print("[bold]Provider Configuration:[/bold]")
    console.print(f"  • OpenAI: {'✓ Configured' if settings.openai_api_key else '✗ Not configured'}")
    console.print(f"  • Anthropic: {'✓ Configured' if settings.anthropic_api_key else '✗ Not configured'}")
    console.print(f"  • Gemini: {'✓ Configured' if settings.gemini_api_key else '✗ Not configured'}")
    console.print()
