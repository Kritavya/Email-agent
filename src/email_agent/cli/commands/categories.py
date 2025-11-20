"""Category management commands."""

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from ...models import EmailCategory, EmailPriority
from ...storage import DatabaseManager

console = Console()
app = typer.Typer()


@app.command()
def list():
    """List email categories and their meanings."""
    console.print(
        Panel.fit(
            "[bold cyan]📊 Email Categories[/bold cyan]\n"
            "Categories help organize emails automatically.",
            border_style="cyan",
        )
    )

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Category", style="cyan", width=15)
    table.add_column("Description", style="white")
    table.add_column("Examples", style="yellow")

    categories_info = [
        (
            "Primary",
            "Important personal or business emails",
            "Work, personal conversations",
        ),
        (
            "Social",
            "Social media notifications and updates",
            "Facebook, LinkedIn, Twitter",
        ),
        (
            "Promotions",
            "Marketing emails, sales, offers",
            "Sales, discounts, ads",
        ),
        (
            "Updates",
            "Newsletters, automated updates",
            "News, subscriptions, reports",
        ),
        (
            "Forums",
            "Forum notifications, discussions",
            "GitHub, Stack Overflow, Reddit",
        ),
        (
            "Spam",
            "Unwanted or suspicious emails",
            "Junk mail, phishing attempts",
        ),
    ]

    for category, description, examples in categories_info:
        table.add_row(category, description, examples)

    console.print("\n")
    console.print(table)
    console.print()


@app.command()
def stats():
    """Show category statistics from your inbox."""
    try:
        db = DatabaseManager()
        email_stats = db.get_email_stats()

        console.print("\n[bold cyan]📊 Category Statistics[/bold cyan]\n")

        if not email_stats.get("categories"):
            console.print("[yellow]No emails found. Sync your inbox first.[/yellow]")
            console.print("Run: [cyan]email-agent sync --since yesterday[/cyan]\n")
            return

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Category", style="cyan")
        table.add_column("Count", style="green", justify="right")
        table.add_column("Percentage", style="yellow", justify="right")
        table.add_column("Bar", style="blue")

        total = email_stats.get("total", 0)
        categories = email_stats.get("categories", {})

        # Sort by count descending
        sorted_categories = sorted(
            categories.items(), key=lambda x: x[1], reverse=True
        )

        for category, count in sorted_categories:
            percentage = (count / total * 100) if total > 0 else 0
            bar_length = int(percentage / 2)  # Scale to max 50 chars
            bar = "█" * bar_length
            table.add_row(
                category.title(), str(count), f"{percentage:.1f}%", bar
            )

        console.print(table)
        console.print(f"\n[bold]Total Emails:[/bold] {total}")
        console.print()

    except Exception as e:
        console.print(f"[red]Failed to show stats: {str(e)}[/red]")


@app.command()
def priorities():
    """Show priority levels and their meanings."""
    console.print(
        Panel.fit(
            "[bold cyan]🎯 Priority Levels[/bold cyan]\n"
            "Priorities help identify which emails need attention first.",
            border_style="cyan",
        )
    )

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Priority", style="cyan", width=10)
    table.add_column("Icon", style="white", width=6)
    table.add_column("Description", style="white")
    table.add_column("When to Use", style="yellow")

    priorities_info = [
        (
            "Urgent",
            "🔴",
            "Requires immediate action",
            "Time-sensitive, critical issues",
        ),
        (
            "High",
            "🟡",
            "Important, needs attention soon",
            "Important deadlines, boss emails",
        ),
        (
            "Normal",
            "🟢",
            "Standard priority",
            "Regular work correspondence",
        ),
        (
            "Low",
            "⚪",
            "Can wait, review when convenient",
            "FYI emails, newsletters",
        ),
    ]

    for priority, icon, description, when_to_use in priorities_info:
        table.add_row(priority, icon, description, when_to_use)

    console.print("\n")
    console.print(table)
    console.print(
        "\n[dim]Tip: Use custom rules to automatically set priorities for specific senders or subjects.[/dim]"
    )
    console.print()
