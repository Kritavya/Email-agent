# New Features Guide

## 1. Multi-AI Provider Support

Your email agent now supports multiple AI providers: **OpenAI**, **Anthropic Claude**, and **Google Gemini**.

### Configuration

Add your API keys to the `.env` file:

```bash
# Choose your AI provider (openai, anthropic, gemini)
AI_PROVIDER=gemini

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# Anthropic Configuration
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_MODEL=claude-3-sonnet-20240229

# Google Gemini Configuration (DEFAULT)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

### Installation

Install the new dependencies:

```bash
pip install -r requirements.txt
```

This will install the `google-generativeai` package for Gemini support.

### Switch AI Provider

Use the CLI command to switch between providers:

```bash
# Interactive provider selection
email-agent config set-ai-provider
```

This command will:
- Show you all available providers (based on configured API keys)
- Let you select which one to use
- Update your `.env` file
- Display the current provider

### View Current Configuration

```bash
email-agent config show
```

This will display:
- Current AI provider
- Which API keys are configured
- Other configuration settings

---

## 2. Custom Email Rules

Create custom rules to automatically categorize, label, or ignore emails based on your preferences.

### List Rules

View all your custom rules:

```bash
# Show all rules
email-agent rules list

# Show only enabled rules
email-agent rules list --enabled-only
```

### Add Custom Rules

Create a new rule interactively:

```bash
email-agent rules add
```

This will guide you through:
1. **Rule name and description**
2. **Conditions** - Define when the rule should apply:
   - Fields: subject, sender, sender_domain, body, recipients
   - Operators: contains, equals, starts_with, ends_with, regex, not_contains
   - Case sensitivity option
3. **Actions** - What to do when conditions match:
   - Set category (primary, social, promotions, updates, forums, spam)
   - Set priority (low, normal, high, urgent)
   - Add tags
   - Mark as read

#### Example Custom Rule

**Rule Name:** "Team Updates"
- **Condition 1:** sender_domain contains "company.com"
- **Condition 2:** subject contains "[Team]"
- **Actions:** 
  - category: primary
  - priority: high
  - tags: ["team", "important"]

### Predefined Templates

Quickly add common rules using templates:

```bash
# Ignore newsletters
email-agent rules add-template newsletter

# Mark promotional emails
email-agent rules add-template promotional

# Filter spam
email-agent rules add-template spam
```

**Newsletter Template:**
- Automatically categorizes emails with "newsletter" or "unsubscribe" as updates
- Adds "newsletter" tag
- Marks as read (optional)

**Promotional Template:**
- Categorizes emails with "% off" or "sale" as promotions
- Sets priority to low

**Spam Template:**
- Identifies suspicious patterns
- Marks as spam
- Marks as read

### Manage Rules

```bash
# Show detailed information about a rule
email-agent rules show <rule_id>

# Enable/disable a rule
email-agent rules toggle <rule_id>

# Remove a rule
email-agent rules remove <rule_id>
```

**Tip:** You only need to type the first few characters of the rule ID (e.g., `email-agent rules remove abc123`).

### Rule Priority

Rules with lower priority numbers are executed first. Default priority is 100.

- Priority 0-50: High priority rules (executed first)
- Priority 51-100: Normal priority rules
- Priority 101+: Low priority rules (executed last)

---

## 3. How It Works Together

1. **Email Collection:** Emails are synced from your inbox
2. **Rule Processing:** Custom rules are applied first (based on priority)
3. **AI Categorization:** If no rules match or category is still "primary", your selected AI provider (Gemini by default) analyzes and categorizes the email
4. **Results:** Emails are organized according to rules and AI insights

---

## Quick Start Examples

### Example 1: Ignore All Newsletters

```bash
email-agent rules add-template newsletter
```

### Example 2: Prioritize Emails from Your Boss

```bash
email-agent rules add
# Name: Boss Emails
# Condition: sender equals boss@company.com
# Actions: priority = urgent, tags = ["boss"]
```

### Example 3: Switch to OpenAI

```bash
email-agent config set-ai-provider
# Select: openai
```

### Example 4: Auto-categorize Project Emails

```bash
email-agent rules add
# Name: Project Alpha
# Condition 1: subject contains "Project Alpha"
# Condition 2: sender_domain contains "company.com"
# Actions: category = primary, tags = ["project-alpha", "work"]
```

---

## Benefits

✅ **Flexibility:** Use the AI provider that works best for you  
✅ **Cost Efficiency:** Gemini is often more cost-effective than OpenAI  
✅ **Automation:** Custom rules reduce manual email management  
✅ **Privacy:** Process sensitive emails with rules instead of AI  
✅ **Customization:** Tailor email organization to your workflow  

---

## Need Help?

- Run `email-agent rules --help` for all rule commands
- Run `email-agent config --help` for configuration commands
- Check the main README.md for general documentation
