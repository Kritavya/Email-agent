# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

Email Agent is an AI-powered CLI email management system with multi-agent orchestration using CrewAI. It features intelligent categorization, thread analysis, CEO-focused intelligence, and daily brief generation.

**Tech Stack**: Python 3.10+, CrewAI, OpenAI GPT-4, SQLAlchemy, Typer (CLI), Textual (TUI), Gmail API

## Development Commands

### Environment Setup
```bash
# Clone and install
git clone https://github.com/haasonsaas/email-agent.git
cd email-agent
python -m venv venv
# Windows PowerShell:
venv\Scripts\activate
# Unix/macOS:
source venv/bin/activate

# Install in development mode
pip install -e .
# Or with dev dependencies
pip install -e ".[dev]"
```

### Testing
```bash
# Run all tests (excluding AI-dependent tests)
pytest tests/ -v --cov=email_agent --cov-report=xml -m "not ai"

# Run with coverage report
pytest --cov=src/email_agent --cov-report=html

# Run specific test markers
pytest -m unit              # Unit tests only
pytest -m integration       # Integration tests
pytest -m database          # Database tests
pytest -m cli               # CLI tests
pytest -m "not slow"        # Exclude slow tests

# Run specific test file
pytest tests/test_agents.py

# Run specific test function
pytest tests/test_agents.py::test_categorizer_agent
```

### Code Quality
```bash
# Format code (required before committing)
black src/email_agent/
isort src/email_agent/

# Lint with ruff
ruff check src/email_agent/

# Type checking
mypy src/email_agent/ --ignore-missing-imports
```

### Running the Agent
```bash
# Initialize agent (interactive setup)
email-agent init setup

# Check installation
email-agent init check

# Quick start workflow
email-agent config add-connector  # Interactive connector setup
email-agent sync --since yesterday
email-agent brief generate --today

# View quick start guide
email-agent quick-start

# Docker
docker-compose up --build -d
docker exec -it email-agent bash
```

### Key CLI Command Groups
```bash
# Init commands (email-agent init <subcommand>)
email-agent init setup      # Interactive setup wizard
email-agent init check      # Verify configuration
email-agent init reset      # Reset all data (dangerous!)

# Config commands (email-agent config <subcommand>)
email-agent config show             # Show current config
email-agent config add-connector    # Add email connector (interactive)
email-agent config list-connectors  # List configured connectors

# Brief commands (email-agent brief <subcommand>)
email-agent brief generate --today  # Generate today's brief
email-agent brief list              # List all briefs
email-agent brief show <date>       # Show specific brief

# Rule commands (email-agent rule <subcommand>)
email-agent rule add <pattern> <category> <priority>
email-agent rule list
email-agent rule delete <rule-id>

# CEO commands (email-agent ceo <subcommand>)
email-agent ceo setup               # Setup CEO label system
email-agent ceo label --limit 200   # Apply CEO labeling
email-agent ceo intelligence        # Run intelligence analysis
```

## Architecture Overview

### Multi-Agent System (CrewAI)
The application uses a crew-based architecture with specialized AI agents:

**Core Agents** (in `src/email_agent/agents/`):
- **CollectorAgent**: Fetches emails from connectors (Gmail API, IMAP)
- **CategorizerAgent**: Applies rules and ML for email classification
- **SummarizerAgent** / **EnhancedSummarizerAgent**: Generates briefs and summaries
- **TriageAgent**: Prioritizes emails and determines urgency
- **SentimentAnalyzer**: Analyzes emotional tone and urgency
- **ThreadAnalyzer**: Tracks conversation context and participants
- **DraftAgent**: Generates reply suggestions and analyzes writing style
- **CommitmentTracker**: Extracts action items and deadlines
- **LearningSystem**: Improves decisions based on user feedback

**Agent Coordination**: `EmailAgentCrew` (in `agents/crew.py`) orchestrates task execution using CrewAI's sequential process. Tasks are defined dynamically and executed through the crew.

### Data Flow
```
External Sources (Gmail/IMAP)
    ↓
CollectorAgent → CategorizerAgent → SummarizerAgent
    ↓                 ↓                    ↓
Database ←─────────────────────────────────┘
    ↓
CLI/TUI ← Rules Engine → Actions/Labels
```

### Storage Layer
- **Database**: SQLite with SQLAlchemy ORM (`src/email_agent/storage/`)
- **Models**: Core data models in `src/email_agent/models.py` and `storage/models.py`
- **Key Tables**: emails, email_threads, rules, connector_configs, feedback_records, commitments
- **Migrations**: Alembic for schema evolution

### Rules Engine
Located in `src/email_agent/rules/`:
- **engine.py**: Basic rule pattern matching
- **advanced_engine.py**: ML-powered rule generation
- **processors.py**: Rule execution and action handling
- **builtin.py**: Gmail-style predefined rules (social, promotions, newsletters, etc.)

Rules support conditions (regex, domain, keywords) and actions (categorize, label, priority).

### CLI Structure
Commands organized in `src/email_agent/cli/commands/`:
- **init.py**: Setup and initialization
- **pull.py**: Email synchronization
- **brief.py**: Daily brief generation
- **inbox.py**: Smart inbox and triage
- **ceo.py**: CEO-focused intelligence features
- **rules.py**: Rule management
- **config.py**: Connector and settings management
- **status.py**: System statistics and health

Main entry point: `cli/main.py` using Typer framework

### Key Design Patterns
1. **Agent Pattern**: Each AI agent is self-contained with clear responsibilities
2. **Repository Pattern**: Data access abstracted through DatabaseManager
3. **Command Pattern**: CLI commands as discrete command objects
4. **Plugin System**: Entry points for extensibility (`email_agent.connectors`, `email_agent.plugins`)

## Development Guidelines

### Testing Strategy
- Use pytest fixtures from `tests/conftest.py` (temp_db, sample_emails, sample_rules, email_crew)
- Mark tests appropriately: `@pytest.mark.unit`, `@pytest.mark.integration`, `@pytest.mark.ai`, `@pytest.mark.slow`
- AI-dependent tests should be marked with `@pytest.mark.ai` and excluded from CI
- Use `--asyncio-mode=auto` for async tests (configured in pytest.ini)

### Code Organization
- **Agent logic**: Place in `src/email_agent/agents/`
- **Data models**: Use Pydantic for validation, SQLAlchemy for persistence
- **Configuration**: Environment variables via `pydantic-settings` in `config.py`
- **Connectors**: Implement BaseConnector interface from `connectors/`
- **CLI commands**: Add to appropriate module in `cli/commands/`

### Working with AI Components
- OpenAI integration: GPT-4 for categorization, summarization, and analysis
- Anthropic (Claude): Alternative LLM support via `anthropic>=0.8.0`
- Token management: Optimize prompts, use caching where possible
- Fallback logic: Always provide rule-based alternatives when LLM unavailable

### Gmail Integration
- OAuth2 flow handled by `connectors/gmail.py` and `connectors/gmail_service.py`
- Requires: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` environment variables
- Tokens stored securely via OS keyring (keyring library)
- Rate limiting: Built-in exponential backoff
- Labels API: Create and apply Gmail labels programmatically

### CEO Intelligence System
Specialized features in `agents/`:
- **enhanced_ceo_labeler.py**: Spam filtering with sender reputation
- **relationship_intelligence.py**: Strategic contact profiling
- **thread_intelligence.py**: Conversation tracking with context
- **unified_ceo_intelligence.py**: Consolidated CEO-focused analysis

These agents perform advanced pattern recognition for VIP contacts, board members, investors, and critical communications.

### Environment Variables
Required:
- `OPENAI_API_KEY`: OpenAI API key for GPT models
- `GOOGLE_CLIENT_ID`: Gmail OAuth client ID
- `GOOGLE_CLIENT_SECRET`: Gmail OAuth client secret

Optional:
- `DATABASE_URL`: Database connection string (default: sqlite:///data/email_agent.db)
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `BRIEF_OUTPUT_DIR`: Directory for saving briefs (default: ./briefs)

### Adding New Agents
1. Create agent class in `src/email_agent/agents/`
2. Implement agent logic with clear input/output contracts
3. Register in `EmailAgentCrew` class (`agents/crew.py`)
4. Add task execution method (e.g., `_execute_your_task`)
5. Update crew initialization to include new agent
6. Add tests in `tests/test_agents.py`

### Adding New CLI Commands
1. Create command module in `cli/commands/`
2. Define Typer app: `app = typer.Typer()`
3. Add command functions with type hints and docstrings
4. Register in `cli/main.py`: `app.add_typer(your_module.app, name="command-name")`
5. Use Rich Console for formatted output
6. Add tests in `tests/test_cli.py`

### Database Migrations
```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Commit Message Format
Use Conventional Commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code formatting
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

## Common Issues & Solutions

### Critical: OpenAI API Key Required
The `sync` command requires an OpenAI API key for AI-powered categorization and summarization.

**Error**: `The api_key client option must be set either by passing api_key to the client or by setting the OPENAI_API_KEY environment variable`

**Solution**:
1. Get an API key from https://platform.openai.com/api-keys
2. Add to `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=sk-proj-your-key-here
   ```
3. Or run `email-agent init setup` and follow the prompts
4. **IMPORTANT**: After adding to `.env`, you may need to restart your shell or reload environment

**Quick verification**:
```bash
# Check if .env file exists and has the key
cat .env | grep OPENAI_API_KEY

# Or on Windows PowerShell:
Get-Content .env | Select-String OPENAI_API_KEY
```

### Windows-Specific
- Use PowerShell for best compatibility
- Path separators: Use `Path()` from pathlib for cross-platform paths
- Virtual environment activation: `venv\Scripts\activate` (not `source`)
- **Environment variable loading**: After modifying `.env`, restart your terminal or use:
  ```powershell
  # PowerShell: Force reload
  Get-Content .env | ForEach-Object {
      if ($_ -match '^([^=]+)=(.*)$') {
          [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
      }
  }
  ```

### Gmail API Setup
1. Create Google Cloud Project at https://console.cloud.google.com/
2. Enable Gmail API
3. Create OAuth 2.0 credentials (Desktop app type)
4. Copy Client ID and Client Secret
5. Run `email-agent config add-connector` and select Gmail
6. First sync will open browser for OAuth authentication

**Note**: The `init setup` command now checks for existing credentials in `.env` and won't ask again if they're already present.

### Database Issues
- **Location**: Database is stored at `~\.email_agent\data.db` (Windows) or `~/.email_agent/data.db` (Unix)
- **Permissions**: Ensure write access to user home directory
- **Reset**: Use `email-agent init reset --yes` to start fresh (WARNING: deletes all data)

### Test Failures
- If OpenAI tests fail: Set `OPENAI_API_KEY=dummy-key-for-tests` for tests
- If database tests fail: Check write permissions in test directory
- If async tests fail: Ensure `pytest-asyncio` installed and `asyncio-mode=auto` set

## Project Structure Reference

```
src/email_agent/
├── agents/          # Multi-agent system (CrewAI)
├── cli/             # Command-line interface (Typer)
├── connectors/      # Email service integrations (Gmail, IMAP)
├── models.py        # Core data models (Pydantic)
├── rules/           # Email categorization rules engine
├── storage/         # Database layer (SQLAlchemy)
├── sdk/             # Plugin system and base interfaces
├── tui/             # Terminal UI (Textual)
├── config.py        # Configuration management
└── performance/     # Performance monitoring

tests/
├── conftest.py      # Pytest fixtures and configuration
├── test_*.py        # Test modules
└── fixtures/        # Test data

docs/
├── development/     # Architecture, contributing, testing guides
├── features/        # Feature documentation
├── setup/           # Setup and configuration guides
└── usage/           # Usage documentation (CLI, TUI, Docker)
```

## Implementation Status

### Fully Implemented Commands
- `email-agent init setup` - Interactive setup wizard ✅
- `email-agent init check` - Configuration verification ✅
- `email-agent init reset` - Reset all data ✅
- `email-agent config show` - Display configuration ✅
- `email-agent config add-connector` - Add email connector (Gmail/IMAP/Outlook) ✅
- `email-agent config list-connectors` - List connectors ✅
- `email-agent sync` - Full email sync with AI processing ✅
- `email-agent stats` - Email statistics ✅
- `email-agent version` - Show version ✅
- `email-agent quick-start` - Quick start guide ✅

### Partially Implemented
- `email-agent brief` commands - Structure exists but may need AI API keys
- `email-agent ceo` commands - CEO intelligence features
- `email-agent rule` commands - Rule management
- `email-agent inbox` commands - Smart inbox features

### Known Command Structure Issues Fixed
The README and other docs previously showed incorrect command syntax. The correct syntax is:
- ❌ `email-agent init` → ✅ `email-agent init setup`
- ❌ `email-agent config add-connector gmail` → ✅ `email-agent config add-connector` (interactive)
- ❌ `email-agent brief --today` → ✅ `email-agent brief generate --today`

All documentation has been updated to reflect the correct command structure.

## Additional Resources

- Main README: [README.md](README.md)
- Architecture: [docs/development/architecture.md](docs/development/architecture.md)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Features: [docs/features/FEATURES.md](docs/features/FEATURES.md)
- Testing Guide: [docs/development/testing.md](docs/development/testing.md)
