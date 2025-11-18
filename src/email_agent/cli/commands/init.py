"""Initialization commands for Email Agent."""

import asyncio
import os
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt

from ...config import settings
from ...storage import DatabaseManager

console = Console()
app = typer.Typer()


@app.command()
def setup():
    """Initialize Email Agent with interactive setup."""

    console.print(
        Panel.fit(
            "[bold cyan]Email Agent Setup[/bold cyan]\n"
            "This will guide you through setting up Email Agent for the first time.",
            title="Welcome",
            border_style="cyan",
        )
    )

    # Create data directories
    setup_directories()

    # Initialize database
    setup_database()

    # Setup API keys
    setup_api_keys()

    # Optional: setup first connector
    if Confirm.ask("\nWould you like to set up your first email connector now?"):
        setup_first_connector()

    console.print(
        Panel.fit(
            "[bold green]Setup Complete![/bold green]\n\n"
            "Next steps:\n"
            "1. Add email connectors: [cyan]email-agent config add-connector[/cyan]\n"
            "2. Pull your first emails: [cyan]email-agent pull[/cyan]\n"
            "3. Generate a daily brief: [cyan]email-agent brief[/cyan]",
            title="Success",
            border_style="green",
        )
    )


def setup_directories():
    """Create necessary directories."""
    try:
        # Create data directory
        data_dir = settings.data_dir
        data_dir.mkdir(parents=True, exist_ok=True)

        # Create logs directory
        logs_dir = settings.logs_dir
        logs_dir.mkdir(parents=True, exist_ok=True)

        # Create briefs directory
        briefs_dir = settings.briefs_dir
        briefs_dir.mkdir(parents=True, exist_ok=True)

        console.print("[green]✓[/green] Created directories:")
        console.print(f"  Data: {data_dir}")
        console.print(f"  Logs: {logs_dir}")
        console.print(f"  Briefs: {briefs_dir}")

    except Exception as e:
        console.print(f"[red]Failed to create directories: {str(e)}[/red]")
        raise typer.Exit(1)


def setup_database():
    """Initialize the database."""
    try:
        with console.status("[bold blue]Initializing database..."):
            DatabaseManager()

        console.print("[green]✓[/green] Database initialized")

    except Exception as e:
        console.print(f"[red]Failed to initialize database: {str(e)}[/red]")
        raise typer.Exit(1)


def setup_first_connector():
    """Setup the first email connector interactively."""
    connector_type = Prompt.ask(
        "Choose connector type", choices=["gmail", "outlook", "imap"], default="gmail"
    )

    if connector_type == "gmail":
        setup_gmail_connector()
    else:
        console.print(
            f"[yellow]{connector_type} connector setup not yet implemented[/yellow]"
        )


def setup_api_keys():
    """Setup API keys for AI features."""
    console.print("\n[bold]API Keys Setup[/bold]")
    
    # Check for existing OpenAI key
    env_file = Path(".env")
    has_openai_key = False
    
    if env_file.exists():
        env_content = env_file.read_text()
        if "OPENAI_API_KEY=" in env_content and "OPENAI_API_KEY=\n" not in env_content:
            has_openai_key = True
            console.print("[green]✓[/green] Found existing OpenAI API key in .env file")
    
    if not has_openai_key:
        console.print(
            "\nYou'll need an OpenAI API key for AI-powered features (categorization, summaries)."
        )
        console.print("Get your API key from: https://platform.openai.com/api-keys\n")
        
        if Confirm.ask("Do you have an OpenAI API key to add now?", default=True):
            openai_key = Prompt.ask("Enter OpenAI API Key", password=True)
            if openai_key:
                save_to_env("OPENAI_API_KEY", openai_key)
                console.print("[green]✓[/green] OpenAI API key saved to .env file")
        else:
            console.print(
                "[yellow]⚠[/yellow] Skipping OpenAI setup. "
                "You can add it later to .env file: OPENAI_API_KEY=your-key"
            )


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


def setup_gmail_connector():
    """Setup Gmail connector."""
    console.print("\n[bold]Gmail Connector Setup[/bold]")
    
    # Check if credentials already exist
    env_file = Path(".env")
    has_credentials = False
    client_id = None
    client_secret = None
    
    if env_file.exists():
        env_content = env_file.read_text()
        if "GOOGLE_CLIENT_ID=" in env_content and "GOOGLE_CLIENT_SECRET=" in env_content:
            has_credentials = True
            console.print("[green]✓[/green] Found existing Google credentials in .env file")
            
            if Confirm.ask("Use existing credentials?", default=True):
                # Load from environment
                client_id = os.getenv("GOOGLE_CLIENT_ID")
                client_secret = os.getenv("GOOGLE_CLIENT_SECRET")
            else:
                has_credentials = False
    
    if not has_credentials:
        console.print(
            "\nYou'll need to create a Google Cloud project and enable the Gmail API."
        )
        console.print("Visit: https://console.cloud.google.com/\n")
        
        client_id = Prompt.ask("Enter Google Client ID")
        client_secret = Prompt.ask("Enter Google Client Secret", password=True)

    if client_id and client_secret:
        # Save to .env file if new credentials
        if not has_credentials or (has_credentials and not os.getenv("GOOGLE_CLIENT_ID")):
            save_to_env("GOOGLE_CLIENT_ID", client_id)
            save_to_env("GOOGLE_CLIENT_SECRET", client_secret)
            console.print("[green]✓[/green] Gmail credentials saved to .env file")

        # Save connector to database
        from ...models import ConnectorConfig
        from ...storage import DatabaseManager
        
        config = ConnectorConfig(
            type="gmail",
            name="Gmail",
            enabled=True,
            config={
                "client_id": client_id,
                "client_secret": client_secret,
            },
            sync_frequency=300,
            max_emails=1000,
        )
        
        try:
            db = DatabaseManager()
            db.save_connector_config(config)
            console.print("[green]✓[/green] Gmail connector saved to database")
        except Exception as e:
            console.print(f"[yellow]⚠[/yellow] Could not save connector to database: {str(e)}")

        # Test the connector
        if Confirm.ask("\nTest Gmail connection now?", default=False):
            test_gmail_connection(client_id, client_secret)


def test_gmail_connection(client_id: str, client_secret: str):
    """Test Gmail connector."""

    async def run_test():
        try:
            from ...connectors import GmailConnector
            from ...models import ConnectorConfig

            config = ConnectorConfig(
                type="gmail",
                name="test_gmail",
                config={"client_id": client_id, "client_secret": client_secret},
            )

            connector = GmailConnector(config.config)

            with console.status("[bold blue]Testing Gmail connection..."):
                success = await connector.authenticate()

            if success:
                console.print("[green]✓[/green] Gmail connection successful!")
            else:
                console.print("[red]✗[/red] Gmail connection failed")

        except Exception as e:
            console.print(f"[red]Gmail test failed: {str(e)}[/red]")

    asyncio.run(run_test())


@app.command()
def check():
    """Check Email Agent installation and configuration."""
    console.print("[bold]Email Agent Configuration Check[/bold]\n")

    checks = [
        ("Data directory", check_data_directory),
        ("Database", check_database),
        ("Environment variables", check_environment),
        ("Connectors", check_connectors),
    ]

    all_passed = True

    for check_name, check_func in checks:
        try:
            result = check_func()
            if result:
                console.print(f"[green]✓[/green] {check_name}")
            else:
                console.print(f"[red]✗[/red] {check_name}")
                all_passed = False
        except Exception as e:
            console.print(f"[red]✗[/red] {check_name}: {str(e)}")
            all_passed = False

    if all_passed:
        console.print("\n[bold green]All checks passed![/bold green]")
    else:
        console.print(
            "\n[bold red]Some checks failed. Run 'email-agent init setup' to fix issues.[/bold red]"
        )


def check_data_directory() -> bool:
    """Check if data directory exists."""
    return settings.data_dir.exists()


def check_database() -> bool:
    """Check if database is accessible."""
    try:
        db = DatabaseManager()
        db.get_email_stats()
        return True
    except Exception:
        return False


def check_environment() -> bool:
    """Check environment configuration."""
    # Check for at least one API key
    return bool(settings.openai_api_key or settings.anthropic_api_key)


def check_connectors() -> bool:
    """Check if connectors are configured."""
    try:
        db = DatabaseManager()
        configs = db.get_connector_configs()
        return len(configs) > 0
    except Exception:
        return False


@app.command()
def reset(
    confirm: bool = typer.Option(False, "--yes", help="Skip confirmation prompt")
):
    """Reset Email Agent configuration (WARNING: This deletes all data)."""

    if not confirm:
        console.print(
            "[bold red]WARNING: This will delete all Email Agent data![/bold red]"
        )
        if not Confirm.ask("Are you sure you want to reset everything?"):
            console.print("Reset cancelled.")
            return

    try:
        # Remove data directory
        import shutil

        if settings.data_dir.exists():
            shutil.rmtree(settings.data_dir)
            console.print(
                f"[green]✓[/green] Removed data directory: {settings.data_dir}"
            )

        # Remove .env file if it exists
        env_file = Path(".env")
        if env_file.exists():
            env_file.unlink()
            console.print("[green]✓[/green] Removed .env file")

        console.print("[bold green]Reset complete![/bold green]")
        console.print("Run 'email-agent init setup' to initialize again.")

    except Exception as e:
        console.print(f"[red]Reset failed: {str(e)}[/red]")
        raise typer.Exit(1)
