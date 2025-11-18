# Email Agent - Quick Start Guide

## Prerequisites
- Python 3.10 or higher
- OpenAI API key (for AI features)
- Google Cloud OAuth credentials (for Gmail)

## Step-by-Step Setup

### 1. Install Dependencies
```bash
# Navigate to project directory
cd email-agent

# Activate virtual environment
# Windows PowerShell:
venv\Scripts\activate
# Unix/macOS:
source venv/bin/activate

# Install in development mode
pip install -e .
```

### 2. Get Your API Keys

#### OpenAI API Key (Required)
1. Visit https://platform.openai.com/api-keys
2. Sign up or log in
3. Click "Create new secret key"
4. Copy the key (starts with `sk-proj-` or `sk-`)
5. Save it - you'll add it in the next step

#### Google OAuth Credentials (For Gmail)
1. Visit https://console.cloud.google.com/
2. Create a new project (or select existing)
3. Enable the Gmail API:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Application type: **Desktop app**
   - Name it (e.g., "Email Agent")
   - Click "Create"
5. Copy the **Client ID** and **Client Secret**

### 3. Initialize Email Agent
```bash
email-agent init setup
```

This interactive wizard will:
1. Create necessary directories
2. Initialize the database
3. Prompt for your OpenAI API key
4. Ask if you want to set up Gmail connector
5. If yes, prompt for Google Client ID and Secret

**Note**: The wizard will detect existing credentials in `.env` and ask if you want to reuse them.

### 4. Verify Setup
```bash
# Check configuration
email-agent config show

# Check if connector is configured
email-agent config list-connectors

# Verify your .env file has the keys
# Windows PowerShell:
Get-Content .env

# Unix/macOS:
cat .env
```

Your `.env` file should look like this:
```env
OPENAI_API_KEY=sk-proj-your-openai-key-here
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
```

### 5. First Email Sync

```bash
# Sync emails from the last day
email-agent sync --since yesterday
```

**What happens on first run:**
1. A browser window will open for Gmail OAuth
2. Sign in to your Google account
3. Grant permissions to the Email Agent
4. Browser closes and sync begins
5. Emails are categorized using AI
6. Results are stored in local database

### 6. View Results

```bash
# View email statistics
email-agent stats

# Generate a daily brief
email-agent brief generate --today

# View all commands
email-agent --help
```

## Troubleshooting

### Error: "The api_key client option must be set..."
**Problem**: OpenAI API key is not loaded

**Solutions**:
1. Check if `.env` file exists in project root:
   ```bash
   ls .env  # Unix
   dir .env # Windows
   ```

2. Verify the key is in `.env`:
   ```bash
   cat .env | grep OPENAI_API_KEY          # Unix
   Get-Content .env | Select-String OPENAI # Windows
   ```

3. If missing, add it manually:
   ```bash
   # Create/edit .env file
   echo "OPENAI_API_KEY=sk-proj-your-key-here" >> .env  # Unix
   # Or use a text editor on Windows
   ```

4. **Important**: Restart your terminal/shell after modifying `.env`

### Error: Gmail connector asks for credentials again
**Problem**: Credentials exist but not detected

**Solution**: The `init setup` command now checks for existing credentials. If prompted:
- Choose "Yes" to use existing credentials when asked
- Or manually run `email-agent config add-connector` and select Gmail

### Database Permission Errors
**Problem**: Cannot write to database

**Solution**: Ensure write permissions to `~\.email_agent\` directory (Windows) or `~/.email_agent/` (Unix)

## Common Commands Reference

```bash
# Setup and Configuration
email-agent init setup              # Interactive setup wizard
email-agent init check              # Verify installation
email-agent config show             # Show current config
email-agent config add-connector    # Add email connector

# Email Operations  
email-agent sync --since yesterday  # Sync recent emails
email-agent sync --since "3 days ago"  # Sync last 3 days
email-agent stats                   # View email statistics

# Brief Generation
email-agent brief generate --today  # Generate today's brief
email-agent brief list              # List all briefs

# Connectors
email-agent config list-connectors  # Show all connectors

# Help
email-agent --help                  # Show all commands
email-agent [command] --help        # Help for specific command
```

## What's Next?

Once setup is complete, you can:
1. Set up **automated rules**: `email-agent rule add <pattern> <category> <priority>`
2. Explore **CEO intelligence features**: `email-agent ceo --help`
3. Try the **interactive dashboard**: `email-agent dashboard`
4. Generate **smart replies**: `email-agent drafts generate`

## Getting Help

- View command help: `email-agent [command] --help`
- Check WARP.md for development guidelines
- See README.md for full feature documentation
- Review docs/usage/cli.md for CLI reference

## Important Notes

1. **API Costs**: The OpenAI API is not free. Monitor your usage at https://platform.openai.com/usage
2. **Privacy**: All emails are stored locally in SQLite database at `~/.email_agent/data.db`
3. **OAuth Tokens**: Gmail OAuth tokens are stored securely in your system's keyring
4. **Rate Limits**: Gmail API has rate limits - the agent handles this automatically with backoff

---

**Ready to go!** Start with `email-agent sync --since yesterday` 🚀
