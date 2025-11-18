"""Configuration management commands."""

import asyncio
import os
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from ...models import ConnectorConfig
from ...storage import DatabaseManager

console = Console()
app = typer.Typer()


@app.command()
def show():
    """Show current configuration."""
    try:
        from ...config import settings

        console.print("\n[bold cyan]Email Agent Configuration[/bold cyan]\n")

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Setting", style="cyan")
        table.add_column("Value", style="green")

        # Add configuration settings
        table.add_row("Database URL", str(settings.database_url))
        table.add_row("Data Directory", str(settings.data_dir))
        table.add_row("Logs Directory", str(settings.logs_dir))
        table.add_row("Briefs Directory", str(settings.briefs_dir))
        table.add_row("Log Level", settings.log_level)
        table.add_row(
            "AI Provider",
            settings.ai_provider,
        )
        table.add_row(
            "OpenAI API Key",
            "Set" if settings.openai_api_key else "Not Set",
        )
        table.add_row(
            "Anthropic API Key",
            "Set" if settings.anthropic_api_key else "Not Set",
        )
        table.add_row(
            "Gemini API Key",
            "Set" if settings.gemini_api_key else "Not Set",
        )
        table.add_row(
            "Google Client ID",
            "Set" if settings.google_client_id else "Not Set",
        )

        console.print(table)
        console.print()

    except Exception as e:
        console.print(f"[red]Failed to show configuration: {str(e)}[/red]")


@app.command()
def add_connector():
    """Add a new email connector (interactive)."""
    console.print(
        Panel.fit(
            "[bold cyan]Add Email Connector[/bold cyan]\n"
            "This will guide you through adding a new email connector.",
            border_style="cyan",
        )
    )

    # Choose connector type
    connector_type = Prompt.ask(
        "\nSelect connector type",
        choices=["gmail", "imap", "outlook"],
        default="gmail",
    )

    if connector_type == "gmail":
        setup_gmail_connector()
    elif connector_type == "imap":
        setup_imap_connector()
    elif connector_type == "outlook":
        setup_outlook_connector()


def setup_gmail_connector():
    """Setup Gmail connector interactively."""
    console.print("\n[bold]Gmail Connector Setup[/bold]")
    console.print(
        "\nYou'll need Google OAuth2 credentials from Google Cloud Console."
    )
    console.print("Visit: [link]https://console.cloud.google.com/[/link]\n")

    # Check if credentials already exist in .env
    env_file = Path(".env")
    has_credentials = False

    if env_file.exists():
        env_content = env_file.read_text()
        if "GOOGLE_CLIENT_ID=" in env_content and "GOOGLE_CLIENT_SECRET=" in env_content:
            has_credentials = True
            console.print("[green]✓[/green] Found existing Google credentials in .env file")

            if not Confirm.ask("Use existing credentials?", default=True):
                has_credentials = False

    client_id = None
    client_secret = None

    if not has_credentials:
        client_id = Prompt.ask("Enter Google Client ID")
        client_secret = Prompt.ask("Enter Google Client Secret", password=True)

        if client_id and client_secret:
            # Save to .env file
            save_to_env("GOOGLE_CLIENT_ID", client_id)
            save_to_env("GOOGLE_CLIENT_SECRET", client_secret)
            console.print("[green]✓[/green] Gmail credentials saved to .env file")
    else:
        # Load from environment
        client_id = os.getenv("GOOGLE_CLIENT_ID")
        client_secret = os.getenv("GOOGLE_CLIENT_SECRET")

    # Create connector config
    connector_name = Prompt.ask("Enter connector name", default="Gmail")

    config = ConnectorConfig(
        type="gmail",
        name=connector_name,
        enabled=True,
        config={
            "client_id": client_id,
            "client_secret": client_secret,
        },
        sync_frequency=300,  # 5 minutes
        max_emails=1000,
    )

    # Save to database
    try:
        db = DatabaseManager()
        if db.save_connector_config(config):
            console.print(
                f"\n[green]✓[/green] Gmail connector '{connector_name}' added successfully!"
            )
            console.print(
                "\nNext steps:\n"
                "  1. Run: [cyan]email-agent sync --since yesterday[/cyan]\n"
                "  2. First run will open browser for OAuth authentication"
            )
        else:
            console.print("[red]Failed to save connector configuration[/red]")

    except Exception as e:
        console.print(f"[red]Failed to add connector: {str(e)}[/red]")


def setup_imap_connector():
    """Setup IMAP connector interactively."""
    console.print("\n[bold]IMAP Connector Setup[/bold]\n")

    server = Prompt.ask("IMAP Server", default="imap.gmail.com")
    port = Prompt.ask("IMAP Port", default="993")
    username = Prompt.ask("Email Address")
    password = Prompt.ask("Password", password=True)
    use_ssl = Confirm.ask("Use SSL/TLS?", default=True)

    connector_name = Prompt.ask("Enter connector name", default=f"IMAP ({server})")

    config = ConnectorConfig(
        type="imap",
        name=connector_name,
        enabled=True,
        config={
            "server": server,
            "port": int(port),
            "use_ssl": use_ssl,
        },
        auth_data={
            "username": username,
            "password": password,
        },
        sync_frequency=300,
        max_emails=1000,
    )

    # Save to database
    try:
        db = DatabaseManager()
        if db.save_connector_config(config):
            console.print(
                f"\n[green]✓[/green] IMAP connector '{connector_name}' added successfully!"
            )
            console.print(
                "\nNext step: Run [cyan]email-agent sync --since yesterday[/cyan]"
            )
        else:
            console.print("[red]Failed to save connector configuration[/red]")

    except Exception as e:
        console.print(f"[red]Failed to add connector: {str(e)}[/red]")


def setup_outlook_connector():
    """Setup Outlook/Microsoft connector."""
    console.print("\n[bold]Outlook/Microsoft 365 Connector Setup[/bold]")
    console.print(
        "\n[yellow]Outlook connector requires Microsoft Graph API credentials.[/yellow]"
    )
    console.print(
        "Visit: [link]https://portal.azure.com/[/link] to set up an app registration.\n"
    )

    client_id = Prompt.ask("Enter Microsoft Client ID")
    client_secret = Prompt.ask("Enter Microsoft Client Secret", password=True)
    tenant_id = Prompt.ask("Enter Tenant ID", default="common")

    if client_id and client_secret:
        save_to_env("MICROSOFT_CLIENT_ID", client_id)
        save_to_env("MICROSOFT_CLIENT_SECRET", client_secret)
        save_to_env("MICROSOFT_TENANT_ID", tenant_id)

    connector_name = Prompt.ask("Enter connector name", default="Outlook")

    config = ConnectorConfig(
        type="outlook",
        name=connector_name,
        enabled=True,
        config={
            "client_id": client_id,
            "client_secret": client_secret,
            "tenant_id": tenant_id,
        },
        sync_frequency=300,
        max_emails=1000,
    )

    try:
        db = DatabaseManager()
        if db.save_connector_config(config):
            console.print(
                f"\n[green]✓[/green] Outlook connector '{connector_name}' added successfully!"
            )
            console.print(
                "\nNext step: Run [cyan]email-agent sync --since yesterday[/cyan]"
            )
        else:
            console.print("[red]Failed to save connector configuration[/red]")

    except Exception as e:
        console.print(f"[red]Failed to add connector: {str(e)}[/red]")


def save_to_env(key: str, value: str):
    """Save or update a key-value pair in .env file."""
    env_file = Path(".env")

    env_content = []
    if env_file.exists():
        env_content = env_file.read_text().splitlines()

    # Update or add the key
    updated = False
    for i, line in enumerate(env_content):
        if line.startswith(f"{key}="):
            env_content[i] = f"{key}={value}"
            updated = True
            break

    if not updated:
        env_content.append(f"{key}={value}")

    env_file.write_text("\n".join(env_content) + "\n")


@app.command()
def set_ai_provider():
    """Set the AI provider for email processing."""
    from ...ai_provider import AIProviderFactory
    from ...config import settings

    console.print(
        Panel.fit(
            "[bold cyan]AI Provider Configuration[/bold cyan]\n"
            "Select which AI provider to use for email categorization and processing.",
            border_style="cyan",
        )
    )

    # Get available providers
    available_providers = AIProviderFactory.get_available_providers()

    if not available_providers:
        console.print(
            "\n[red]No AI providers are currently available.[/red]\n"
            "Please configure at least one API key in your .env file:\n"
            "  - OPENAI_API_KEY for OpenAI\n"
            "  - ANTHROPIC_API_KEY for Anthropic Claude\n"
            "  - GEMINI_API_KEY for Google Gemini"
        )
        return

    console.print("\n[bold]Available Providers:[/bold]")
    for provider in available_providers:
        current = " (current)" if provider == settings.ai_provider else ""
        console.print(f"  - {provider}{current}")

    # Select provider
    provider = Prompt.ask(
        "\nSelect AI provider",
        choices=available_providers,
        default=settings.ai_provider if settings.ai_provider in available_providers else available_providers[0],
    )

    # Update .env file
    save_to_env("AI_PROVIDER", provider)

    console.print(f"\n[green]✓[/green] AI provider set to: [cyan]{provider}[/cyan]")
    console.print(
        "\n[yellow]Note:[/yellow] Restart the application for changes to take effect."
    )


@app.command()
def list_connectors():
    """List configured connectors."""
    try:
        db = DatabaseManager()
        connectors = db.get_connector_configs(enabled_only=False)

        if not connectors:
            console.print(
                "[yellow]No connectors configured.[/yellow]\n"
                "Run [cyan]email-agent config add-connector[/cyan] to add one."
            )
            return

        console.print("\n[bold cyan]Configured Email Connectors[/bold cyan]\n")

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Name", style="cyan")
        table.add_column("Type", style="yellow")
        table.add_column("Enabled", style="green")
        table.add_column("Last Sync", style="blue")
        table.add_column("Sync Frequency", style="magenta")

        for connector in connectors:
            enabled_str = "✓" if connector.enabled else "✗"
            last_sync_str = (
                connector.last_sync.strftime("%Y-%m-%d %H:%M")
                if connector.last_sync
                else "Never"
            )
            freq_str = f"{connector.sync_frequency}s"

            table.add_row(
                connector.name,
                connector.type,
                enabled_str,
                last_sync_str,
                freq_str,
            )

        console.print(table)
        console.print()

    except Exception as e:
        console.print(f"[red]Failed to list connectors: {str(e)}[/red]")
