# Priority Indicator Guide

## Visual Priority System

The email agent uses colored circles to indicate email priority levels, with **red representing the highest priority**.

### Priority Levels

```
🔴 URGENT    - Requires immediate action
🟡 HIGH      - Important, needs attention soon  
🟢 NORMAL    - Standard priority
⚪ LOW       - Can wait, review when convenient
```

---

## Detailed Breakdown

### 🔴 Urgent (Red Circle)
**When to Use:**
- Time-sensitive deadlines (due today/tomorrow)
- Critical issues requiring immediate response
- Emergency notifications
- Direct requests from executives/management

**Examples:**
- "URGENT: Production server down"
- "Meeting in 30 minutes - need your input"
- "Critical bug in production"

---

### 🟡 High (Yellow Circle)
**When to Use:**
- Important deadlines (this week)
- Emails from your boss or key stakeholders
- Important project updates
- Action items that need attention soon

**Examples:**
- "Project deadline Friday - please review"
- "Important: Contract review needed"
- Weekly team updates from management

---

### 🟢 Normal (Green Circle)
**When to Use:**
- Regular work correspondence
- Standard meetings and updates
- General inquiries
- Routine communication

**Examples:**
- Team collaboration emails
- Project status updates
- Meeting invites (not urgent)
- Regular work requests

---

### ⚪ Low (White Circle)
**When to Use:**
- FYI emails (no action required)
- Newsletters and subscriptions
- Marketing emails
- Non-critical notifications
- CC'd emails where you're not the primary recipient

**Examples:**
- Company newsletters
- Industry news subscriptions
- Marketing/promotional emails
- Automated system notifications

---

## Setting Priorities with Rules

You can automatically set priorities using custom rules:

### Example: Boss Emails → Urgent
```bash
email-agent rules add
# Name: Boss Emails
# Condition: sender equals boss@company.com
# Action: priority = urgent
```

### Example: Newsletters → Low
```bash
email-agent rules add-template newsletter
# Automatically sets newsletters to low priority
```

---

## Viewing Priorities

### In the Dashboard (TUI)
The colored circles appear in the "Priority" column of the email list.

### In CLI Commands
```bash
# View priority guide
email-agent categories priorities

# See emails by priority with smart inbox
email-agent inbox smart
```

---

## Color Meaning Summary

| Color  | Priority | Urgency Level | Action Timeline |
|--------|----------|---------------|-----------------|
| 🔴 Red | Urgent   | Highest       | Today/Now       |
| 🟡 Yellow | High  | High          | This week       |
| 🟢 Green | Normal | Medium        | This/next week  |
| ⚪ White | Low    | Lowest        | When convenient |

---

## Tips

1. **Don't overuse Urgent**: Reserve red circles for truly time-sensitive items
2. **Use rules**: Automate priority assignment based on senders or keywords
3. **Review regularly**: Check high-priority emails first thing each day
4. **Batch low-priority**: Process white circle emails in dedicated time blocks

---

## Quick Commands

```bash
# View this guide
email-agent categories priorities

# Set up automatic priority rules
email-agent rules add

# View current priority distribution
email-agent categories stats
```
