"""Rule management commands."""

import uuid
from datetime import datetime
from typing import List, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from ...models import EmailCategory, EmailPriority, EmailRule, RuleCondition
from ...rules import RulesEngine
from ...storage import DatabaseManager

console = Console()
app = typer.Typer()


@app.command()
def list(enabled_only: bool = typer.Option(False, "--enabled-only", "-e", help="Show only enabled rules")):
    """List all categorization rules."""
    try:
        db = DatabaseManager()
        rules = db.get_rules(enabled_only=enabled_only)

        if not rules:
            console.print(
                "[yellow]No rules found.[/yellow]\n"
                "Run [cyan]email-agent rules add[/cyan] to create one."
            )
            return

        console.print(f"\n[bold cyan]Email Categorization Rules[/bold cyan] ({len(rules)} rules)\n")

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan", width=8)
        table.add_column("Name", style="yellow")
        table.add_column("Priority", style="green", width=8)
        table.add_column("Enabled", style="blue", width=8)
        table.add_column("Conditions", style="white")
        table.add_column("Actions", style="magenta")

        for rule in rules:
            rule_id_short = rule.id[:8]
            enabled_str = "✓" if rule.enabled else "✗"
            conditions_str = f"{len(rule.conditions)} conditions"
            actions_str = ", ".join([f"{k}={v}" for k, v in rule.actions.items()])

            table.add_row(
                rule_id_short,
                rule.name,
                str(rule.priority),
                enabled_str,
                conditions_str,
                actions_str,
            )

        console.print(table)
        console.print()

    except Exception as e:
        console.print(f"[red]Failed to list rules: {str(e)}[/red]")


@app.command()
def add():
    """Add a new categorization rule interactively."""
    console.print(
        Panel.fit(
            "[bold cyan]Create Email Categorization Rule[/bold cyan]\n"
            "Define rules to automatically categorize, label, or ignore emails.",
            border_style="cyan",
        )
    )

    # Rule details
    name = Prompt.ask("\nRule name")
    description = Prompt.ask("Rule description", default="")

    # Priority
    priority = int(Prompt.ask("Priority (lower = higher priority)", default="100"))

    # Conditions
    console.print("\n[bold]Add Conditions[/bold]")
    conditions = []

    while True:
        console.print(f"\n[cyan]Condition {len(conditions) + 1}[/cyan]")

        field = Prompt.ask(
            "Field to check",
            choices=["subject", "sender", "sender_domain", "body", "recipients"],
            default="subject",
        )

        operator = Prompt.ask(
            "Operator",
            choices=["contains", "equals", "starts_with", "ends_with", "regex", "not_contains"],
            default="contains",
        )

        value = Prompt.ask("Value to match")
        case_sensitive = Confirm.ask("Case sensitive?", default=False)

        conditions.append(
            RuleCondition(
                field=field,
                operator=operator,
                value=value,
                case_sensitive=case_sensitive,
            )
        )

        if not Confirm.ask("Add another condition?", default=False):
            break

    # Actions
    console.print("\n[bold]Define Actions[/bold]")
    actions = {}

    if Confirm.ask("Set category?", default=True):
        category = Prompt.ask(
            "Category",
            choices=[cat.value for cat in EmailCategory],
            default="primary",
        )
        actions["category"] = category

    if Confirm.ask("Set priority?", default=False):
        priority_level = Prompt.ask(
            "Priority level",
            choices=[p.value for p in EmailPriority],
            default="normal",
        )
        actions["priority"] = priority_level

    if Confirm.ask("Add tags?", default=False):
        tags_input = Prompt.ask("Tags (comma-separated)")
        tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()]
        if tags:
            actions["tags"] = tags

    if Confirm.ask("Mark as read?", default=False):
        actions["is_read"] = True

    # Create rule
    rule = EmailRule(
        id=str(uuid.uuid4()),
        name=name,
        description=description,
        conditions=conditions,
        actions=actions,
        enabled=True,
        priority=priority,
        created_at=datetime.now(),
        last_modified=datetime.now(),
    )

    # Save to database
    try:
        db = DatabaseManager()
        if db.save_rule(rule):
            console.print(f"\n[green]✓[/green] Rule '[cyan]{name}[/cyan]' created successfully!")
            console.print(f"Rule ID: [yellow]{rule.id}[/yellow]")
        else:
            console.print("[red]Failed to save rule[/red]")
    except Exception as e:
        console.print(f"[red]Failed to create rule: {str(e)}[/red]")


@app.command()
def remove(rule_id: str):
    """Remove a categorization rule."""
    try:
        db = DatabaseManager()

        # Get rule details first
        rules = db.get_rules(enabled_only=False)
        rule = next((r for r in rules if r.id.startswith(rule_id)), None)

        if not rule:
            console.print(f"[red]Rule '{rule_id}' not found[/red]")
            return

        # Confirm deletion
        if not Confirm.ask(
            f"Are you sure you want to delete rule '[cyan]{rule.name}[/cyan]'?",
            default=False,
        ):
            console.print("[yellow]Cancelled[/yellow]")
            return

        # Delete rule
        if db.delete_rule(rule.id):
            console.print(f"[green]✓[/green] Rule '[cyan]{rule.name}[/cyan]' deleted successfully")
        else:
            console.print("[red]Failed to delete rule[/red]")

    except Exception as e:
        console.print(f"[red]Failed to remove rule: {str(e)}[/red]")


@app.command()
def show(rule_id: str):
    """Show detailed information about a rule."""
    try:
        db = DatabaseManager()
        rules = db.get_rules(enabled_only=False)
        rule = next((r for r in rules if r.id.startswith(rule_id)), None)

        if not rule:
            console.print(f"[red]Rule '{rule_id}' not found[/red]")
            return

        console.print(f"\n[bold cyan]Rule: {rule.name}[/bold cyan]\n")
        console.print(f"ID: [yellow]{rule.id}[/yellow]")
        console.print(f"Description: {rule.description or 'N/A'}")
        console.print(f"Priority: {rule.priority}")
        console.print(f"Enabled: {'Yes' if rule.enabled else 'No'}")
        console.print(f"Created: {rule.created_at.strftime('%Y-%m-%d %H:%M')}")
        console.print(f"Modified: {rule.last_modified.strftime('%Y-%m-%d %H:%M')}")

        console.print("\n[bold]Conditions:[/bold]")
        for i, cond in enumerate(rule.conditions, 1):
            console.print(
                f"  {i}. {cond.field} {cond.operator} '{cond.value}' "
                f"(case_sensitive={cond.case_sensitive})"
            )

        console.print("\n[bold]Actions:[/bold]")
        for key, value in rule.actions.items():
            console.print(f"  - {key}: {value}")

        console.print()

    except Exception as e:
        console.print(f"[red]Failed to show rule: {str(e)}[/red]")


@app.command()
def toggle(rule_id: str):
    """Toggle a rule's enabled status."""
    try:
        db = DatabaseManager()
        rules = db.get_rules(enabled_only=False)
        rule = next((r for r in rules if r.id.startswith(rule_id)), None)

        if not rule:
            console.print(f"[red]Rule '{rule_id}' not found[/red]")
            return

        # Toggle enabled status
        rule.enabled = not rule.enabled
        rule.last_modified = datetime.now()

        if db.save_rule(rule):
            status = "enabled" if rule.enabled else "disabled"
            console.print(
                f"[green]✓[/green] Rule '[cyan]{rule.name}[/cyan]' {status}"
            )
        else:
            console.print("[red]Failed to update rule[/red]")

    except Exception as e:
        console.print(f"[red]Failed to toggle rule: {str(e)}[/red]")


@app.command()
def add_template(template: str = typer.Argument(..., help="Template name: newsletter, promotional, or spam")):
    """Add a rule from a predefined template."""
    templates = {
        "newsletter": {
            "name": "Ignore Newsletters",
            "description": "Automatically categorize newsletter emails as updates or mark as read",
            "conditions": [
                RuleCondition(
                    field="subject",
                    operator="contains",
                    value="newsletter",
                    case_sensitive=False,
                ),
                RuleCondition(
                    field="subject",
                    operator="contains",
                    value="unsubscribe",
                    case_sensitive=False,
                ),
            ],
            "actions": {"category": "updates", "tags": ["newsletter"], "is_read": True},
        },
        "promotional": {
            "name": "Mark Promotional Emails",
            "description": "Automatically categorize promotional emails",
            "conditions": [
                RuleCondition(
                    field="subject",
                    operator="contains",
                    value="% off",
                    case_sensitive=False,
                ),
                RuleCondition(
                    field="subject",
                    operator="contains",
                    value="sale",
                    case_sensitive=False,
                ),
            ],
            "actions": {"category": "promotions", "priority": "low"},
        },
        "spam": {
            "name": "Mark Potential Spam",
            "description": "Identify and mark potential spam emails",
            "conditions": [
                RuleCondition(
                    field="subject",
                    operator="contains",
                    value="congratulations you won",
                    case_sensitive=False,
                ),
            ],
            "actions": {"category": "spam", "is_read": True},
        },
    }

    if template.lower() not in templates:
        console.print(
            f"[red]Unknown template: {template}[/red]\n"
            f"Available templates: {', '.join(templates.keys())}"
        )
        return

    template_data = templates[template.lower()]

    rule = EmailRule(
        id=str(uuid.uuid4()),
        name=template_data["name"],
        description=template_data["description"],
        conditions=template_data["conditions"],
        actions=template_data["actions"],
        enabled=True,
        priority=100,
        created_at=datetime.now(),
        last_modified=datetime.now(),
    )

    try:
        db = DatabaseManager()
        if db.save_rule(rule):
            console.print(
                f"[green]✓[/green] Template rule '[cyan]{rule.name}[/cyan]' added successfully!"
            )
        else:
            console.print("[red]Failed to save rule[/red]")
    except Exception as e:
        console.print(f"[red]Failed to add template: {str(e)}[/red]")
