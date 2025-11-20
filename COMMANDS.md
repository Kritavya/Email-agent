# Email Agent - Command Reference

## Quick Start Commands

### System Status
```bash
# Show overall system status
email-agent status show

# Show AI agent configuration
email-agent status agents
```

### Email Categories
```bash
# List all email categories and their meanings
email-agent categories list

# Show category statistics from your inbox
email-agent categories stats

# Show priority levels guide (🔴 Urgent, 🟡 High, 🟢 Normal, ⚪ Low)
email-agent categories priorities
```

### Configuration
```bash
# Show current configuration
email-agent config show

# Switch AI provider (OpenAI/Anthropic/Gemini)
email-agent config set-ai-provider

# Add email connector
email-agent config add-connector

# List configured connectors
email-agent config list-connectors
```

### Custom Rules
```bash
# List all rules
email-agent rules list

# List only enabled rules
email-agent rules list --enabled-only

# Add a new custom rule (interactive)
email-agent rules add

# Add predefined template rules
email-agent rules add-template newsletter
email-agent rules add-template promotional
email-agent rules add-template spam

# Show rule details
email-agent rules show <rule_id>

# Enable/disable a rule
email-agent rules toggle <rule_id>

# Remove a rule
email-agent rules remove <rule_id>
```

### Smart Inbox
```bash
# Create smart inbox with AI triage
email-agent inbox smart

# Show priority inbox only
email-agent inbox priority

# Show auto-archived emails
email-agent inbox archived

# Show triage statistics
email-agent inbox stats

# Show learning insights
email-agent inbox learning

# Show sender importance scores
email-agent inbox senders

# Provide feedback on email triage
email-agent inbox feedback <email_id> <decision>
# decision: priority_inbox, regular_inbox, auto_archive, spam_folder
```

### Email Sync
```bash
# Sync emails from yesterday
email-agent pull --since yesterday

# Sync emails from specific date
email-agent pull --since 2024-01-01

# Sync last 7 days
email-agent pull --since "7 days ago"
```

### Initialization
```bash
# Initialize email agent (first time setup)
email-agent init

# Validate configuration
email-agent init validate
```

## Priority Indicators

| Priority | Icon | Meaning | When to Use |
|----------|------|---------|-------------|
| Urgent   | 🔴   | Requires immediate action | Time-sensitive, critical issues |
| High     | 🟡   | Important, needs attention soon | Important deadlines, boss emails |
| Normal   | 🟢   | Standard priority | Regular work correspondence |
| Low      | ⚪   | Can wait, review when convenient | FYI emails, newsletters |

## Category Meanings

| Category   | Description | Examples |
|------------|-------------|----------|
| Primary    | Important personal or business emails | Work, personal conversations |
| Social     | Social media notifications | Facebook, LinkedIn, Twitter |
| Promotions | Marketing emails, sales, offers | Sales, discounts, ads |
| Updates    | Newsletters, automated updates | News, subscriptions, reports |
| Forums     | Forum notifications, discussions | GitHub, Stack Overflow, Reddit |
| Spam       | Unwanted or suspicious emails | Junk mail, phishing attempts |

## Tips

1. **Set up AI provider first:**
   ```bash
   email-agent config set-ai-provider
   ```

2. **Add newsletter filter:**
   ```bash
   email-agent rules add-template newsletter
   ```

3. **Check what the system has learned:**
   ```bash
   email-agent inbox learning
   ```

4. **View priority indicators:**
   ```bash
   email-agent categories priorities
   ```

5. **Monitor system performance:**
   ```bash
   email-agent status show
   ```

## Troubleshooting

**No emails showing?**
```bash
# Sync your inbox first
email-agent pull --since yesterday
```

**Want to see AI provider status?**
```bash
email-agent status agents
```

**Rules not working?**
```bash
# Check if rules are enabled
email-agent rules list --enabled-only
```

**Change AI provider?**
```bash
email-agent config set-ai-provider
```
