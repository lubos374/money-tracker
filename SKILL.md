---
name: voice-expense-tracker
description: Build a voice-first expense tracker using Python FastAPI backend, Telegram Bot client, Groq APIs (Whisper + Llama), and SQLite database. Deployed via Docker on Hetzner server. User speaks expenses in English or Slovak, system transcribes, parses with AI, and stores/queries automatically.
---

# Voice Expense Tracker

## Overview

A voice-first personal expense tracker. The user sends voice messages via Telegram, the system transcribes speech using Groq Whisper, parses intent using Groq Llama, and either logs the expense or answers a natural language query about spending history.

**The user is building this for personal use. Budget is zero additional cost — everything runs on an existing Hetzner server using free-tier Groq APIs.**

---

## Architecture

```
[Telegram Voice Message]
        │
        ▼
[Hetzner Server - Docker Container]
        │
        ├── FastAPI Backend
        │     │
        │     ├── Receives voice from Telegram Bot
        │     ├── Sends audio to Groq Whisper API → text
        │     ├── Sends text to Groq Llama API → structured JSON
        │     │
        │     ├── LOG intent → INSERT into SQLite
        │     └── QUERY intent → Execute validated SQL → return results
        │
        └── Telegram Bot Reply (confirmation or query answer)
```

### Key constraint: The user develops locally on Mac M1 8GB RAM, deploys via Docker to Hetzner (4GB RAM, Docker + n8n already running).

---

## Tech Stack (MANDATORY — do not substitute)

| Component | Technology | Notes |
|-----------|-----------|-------|
| **Language** | Python 3.11+ | Use async throughout |
| **Framework** | FastAPI | Async, lightweight |
| **Telegram** | python-telegram-bot v20+ | Async version, NOT v13 |
| **Transcription** | Groq Whisper API (`whisper-large-v3-turbo`) | Free tier, OpenAI-compatible endpoint |
| **AI Parsing** | Groq Llama API (`llama-3.3-70b-versatile`) | Free tier, OpenAI-compatible endpoint |
| **Database** | SQLite via aiosqlite | Async SQLite, single file, zero setup |
| **Deployment** | Docker + docker-compose | On Hetzner server |
| **Config** | Environment variables via .env file | Never hardcode API keys |

### API Endpoints

- Groq base URL: `https://api.groq.com/openai/v1`
- Whisper endpoint: `/audio/transcriptions`
- Chat endpoint: `/chat/completions`
- Both use the same GROQ_API_KEY in Authorization header
- Both are OpenAI-compatible — use the `openai` Python package with custom base_url

---

## Project Structure

```
voice-expense-tracker/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example              # Template for environment variables
├── .gitignore
├── README.md
│
├── app/
│   ├── __init__.py
│   ├── main.py               # FastAPI app + Telegram bot startup
│   ├── config.py             # Settings from env vars (pydantic-settings)
│   │
│   ├── bot/
│   │   ├── __init__.py
│   │   └── handlers.py       # Telegram message handlers (voice, text, commands)
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── transcription.py  # Groq Whisper API calls
│   │   ├── ai_parser.py      # Groq Llama API calls + system prompt
│   │   └── expense.py        # Business logic: log expense, run query
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py     # Async SQLite connection + init
│   │   ├── models.py         # Table creation SQL
│   │   └── queries.py        # Predefined query templates
│   │
│   └── utils/
│       ├── __init__.py
│       └── formatting.py     # Format expense confirmations and query results
│
├── data/
│   └── .gitkeep              # SQLite DB file goes here (expenses.db)
│
└── tests/
    ├── test_parser.py        # Test AI parsing with sample inputs
    └── test_queries.py       # Test query template matching
```

---

## Database Schema

### SQLite — Single table for MVP

```sql
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL,
    currency TEXT NOT NULL DEFAULT 'EUR',
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT (datetime('now')),
    language TEXT DEFAULT 'en',
    raw_transcript TEXT,
    created_date TEXT GENERATED ALWAYS AS (date(created_at)) STORED
);

-- Indexes for fast queries
CREATE INDEX IF NOT EXISTS idx_created_at ON expenses(created_at);
CREATE INDEX IF NOT EXISTS idx_category ON expenses(category);
CREATE INDEX IF NOT EXISTS idx_category_date ON expenses(category, created_at);
CREATE INDEX IF NOT EXISTS idx_created_date ON expenses(created_date);
```

**IMPORTANT:** The `created_date` generated column enables fast daily grouping without date functions in every query.

---

## Expense Categories

Exactly 12 categories. Do not add or remove without user request:

```python
CATEGORIES = [
    "Food & Drinks",
    "Transport",
    "Cigarettes",
    "Subscriptions",
    "Shopping",
    "Entertainment",
    "Housing",
    "Health",
    "Education",
    "Travel",
    "Gifts",
    "Other"
]
```

---

## Groq API Integration

### Whisper Transcription

```python
# Use openai package with Groq base URL
from openai import AsyncOpenAI

groq_client = AsyncOpenAI(
    api_key=settings.GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

async def transcribe_audio(audio_bytes: bytes, filename: str = "voice.ogg") -> str:
    """Transcribe audio using Groq Whisper API."""
    transcript = await groq_client.audio.transcriptions.create(
        model="whisper-large-v3-turbo",
        file=(filename, audio_bytes),
        prompt="euros, cigarettes, Netflix, Bolt, subscription, taxi, coffee, rent, bouldering, transport, shopping",
        response_format="text",
        temperature=0.0
    )
    return transcript.strip()
```

**CRITICAL NOTES:**
- The `prompt` parameter biases Whisper toward common expense vocabulary — improves accuracy for accented speech
- Use `temperature=0.0` for most deterministic transcription
- Telegram voice messages are in OGG format — Whisper accepts this directly, no conversion needed
- Free tier max file size: 25MB (voice messages are typically <1MB)

### Llama AI Parsing

The AI parser uses a structured system prompt and returns JSON. **Use Option B (parameter extraction, NOT SQL generation)** for safety:

```python
SYSTEM_PROMPT = """You are an expense tracking assistant. Current datetime: {current_datetime}

Available categories: {categories}

The user will say something that is EITHER:
1. LOGGING an expense (e.g. "I spent 3 euros on cigarettes", "coffee 2.50", "taxi 15 euros")
2. QUERYING their expenses (e.g. "how much on cigarettes last year", "show march expenses")

Respond ONLY with valid JSON, no other text.

For LOG intent:
{{
  "intent": "log",
  "amount": <number>,
  "currency": "EUR",
  "category": "<one of the available categories>",
  "description": "<brief description>"
}}

For QUERY intent:
{{
  "intent": "query",
  "query_type": "<one of: sum, count, list, average, compare, top_categories>",
  "category": "<category or null for all>",
  "period": "<one of: today, yesterday, this_week, last_week, this_month, last_month, this_year, last_year, custom>",
  "start_date": "<YYYY-MM-DD or null>",
  "end_date": "<YYYY-MM-DD or null>",
  "limit": <number or null>,
  "response_language": "<en or sk>"
}}

If the user speaks Slovak, set response_language to "sk".
If you cannot determine the amount, set amount to 0 and add "UNCLEAR" to description.
Always pick the closest matching category. Use "Other" only as last resort.
For relative dates like "last year" or "this month", calculate the actual dates based on current datetime.
"""
```

**CRITICAL: Do NOT let Llama generate raw SQL.** The system uses predefined query templates that get filled with the extracted parameters. This prevents SQL injection and hallucinated queries.

### Query Templates (in database/queries.py)

```python
QUERY_TEMPLATES = {
    "sum": "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE {conditions}",
    "count": "SELECT COUNT(*) as count FROM expenses WHERE {conditions}",
    "list": "SELECT * FROM expenses WHERE {conditions} ORDER BY created_at DESC LIMIT {limit}",
    "average": "SELECT COALESCE(AVG(amount), 0) as average FROM expenses WHERE {conditions}",
    "top_categories": """
        SELECT category, SUM(amount) as total, COUNT(*) as count
        FROM expenses WHERE {conditions}
        GROUP BY category ORDER BY total DESC LIMIT {limit}
    """,
    "compare": """
        SELECT
            SUM(CASE WHEN {period1_condition} THEN amount ELSE 0 END) as period1_total,
            SUM(CASE WHEN {period2_condition} THEN amount ELSE 0 END) as period2_total
        FROM expenses
    """
}
```

Build conditions from the parsed parameters using parameterized queries (? placeholders). NEVER concatenate user input into SQL strings.

---

## Telegram Bot Handlers

### Commands

| Command | Action |
|---------|--------|
| `/start` | Welcome message + instructions |
| `/help` | List commands and example phrases |
| `/today` | Quick summary of today's expenses |
| `/week` | This week's summary |
| `/month` | This month's summary |
| `/last` | Show last 5 expenses |
| `/delete` | Delete the most recent expense |
| `/export` | Export all data as CSV file sent via Telegram |

### Voice Message Handler

```
1. Download OGG file from Telegram
2. Send to Groq Whisper → get text
3. Send text to Groq Llama → get JSON
4. Parse JSON:
   - If "intent": "log" → validate fields → INSERT into SQLite → reply with confirmation
   - If "intent": "query" → map to query template → execute → format results → reply
5. On any error → reply with friendly error message, never crash
```

### Text Message Handler

Same pipeline as voice, but skip the Whisper step. User types "3 euros coffee" → goes straight to Llama parsing. This is useful as a fallback when voice isn't convenient.

### Confirmation Format

For LOG:
```
✓ €3.00 — Cigarettes — cigarettes
   16 Feb 2026, 14:32
```

For QUERY:
```
📊 Cigarettes — Last Year (2025)
   Total: €187.50
   Count: 63 expenses
   Average: €2.98/expense
```

For TOP CATEGORIES:
```
📊 Top Categories — This Month
   1. Food & Drinks: €124.30 (23 expenses)
   2. Transport: €67.00 (12 expenses)
   3. Cigarettes: €45.00 (15 expenses)
   Total: €236.30
```

---

## Environment Variables (.env)

```env
# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# Groq API
GROQ_API_KEY=your_groq_api_key

# Database
DATABASE_PATH=data/expenses.db

# App
DEFAULT_CURRENCY=EUR
LOG_LEVEL=INFO
ALLOWED_USER_IDS=123456789  # Comma-separated Telegram user IDs, SECURITY: only process messages from these users
```

**SECURITY:** The `ALLOWED_USER_IDS` check is mandatory. Without it, anyone who discovers the bot can log expenses or query your data. Check this on EVERY incoming message before processing.

---

## Docker Setup

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ app/

RUN mkdir -p data

CMD ["python", "-m", "app.main"]
```

### docker-compose.yml

```yaml
version: "3.8"
services:
  expense-tracker:
    build: .
    container_name: expense-tracker
    restart: unless-stopped
    env_file: .env
    volumes:
      - ./data:/app/data  # Persist SQLite database
    networks:
      - default
```

**CRITICAL:** The `volumes` mount ensures the SQLite database persists across container restarts and rebuilds. Without this, you lose all data on container restart.

### requirements.txt

```
fastapi>=0.104.0
uvicorn>=0.24.0
python-telegram-bot>=20.7
openai>=1.6.0
aiosqlite>=0.19.0
pydantic-settings>=2.1.0
python-dotenv>=1.0.0
```

---

## Error Handling

### Groq API Errors
- **429 Rate Limit:** Unlikely for personal use, but implement simple retry with 2-second delay
- **500/503 Server Error:** Reply "Service temporarily unavailable, try again in a moment"
- **Timeout:** Set 30-second timeout on all Groq API calls

### Parsing Errors
- **Llama returns invalid JSON:** Try to extract JSON from the response using regex fallback. If still fails, ask user to rephrase.
- **Missing amount:** Reply "I couldn't determine the amount. Can you try again? Example: '3 euros coffee'"
- **Unknown category:** Default to "Other", include note in confirmation

### General
- Never let the bot crash silently. Every exception should result in a user-facing message.
- Log all errors to stdout (Docker logs will capture them)
- Log every transcription and parsed result at DEBUG level for troubleshooting

---

## Offline Behavior

Telegram natively handles offline queueing. If the user sends a voice message while offline, Telegram holds it and delivers when connectivity returns. The bot then processes it normally. No special offline logic is needed in the backend.

The `created_at` timestamp is set by the server at processing time, NOT when the user recorded the message. This is acceptable for MVP. Future improvement: extract Telegram message timestamp and use that instead.

---

## Development Workflow

The user develops on Mac M1 (8GB RAM) and deploys to Hetzner via Docker.

### Local Development
```bash
# Clone and setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Copy env template and fill in keys
cp .env.example .env
# Edit .env with real TELEGRAM_BOT_TOKEN and GROQ_API_KEY

# Run locally
python -m app.main
```

### Deploy to Hetzner
```bash
# SSH to server, clone repo, add .env, then:
docker-compose up -d --build

# View logs
docker-compose logs -f expense-tracker

# Restart after changes
docker-compose up -d --build
```

---

## Testing Checklist

Before considering the MVP done, verify:

1. **Voice logging (English):** Send "3 euros cigarettes" → confirms €3.00, Cigarettes category
2. **Voice logging (Slovak):** Send "káva dva eurá" → confirms €2.00, Food & Drinks category
3. **Voice logging (casual):** Send "grabbed smokes for three fifty" → confirms €3.50, Cigarettes
4. **Amount parsing:** "four fifty" = 4.50, "about twenty" = 20.00, "fifteen" = 15.00
5. **Text input:** Type "taxi 12 euros" → same result as voice
6. **Query - sum:** "How much on cigarettes this month?" → returns correct total
7. **Query - list:** "Show last 5 expenses" → returns last 5 with dates
8. **Query - top:** "Top spending categories this month" → returns ranked list
9. **Query - compare:** "This month vs last month" → side-by-side comparison
10. **Commands:** /today, /week, /month, /last, /delete, /export all work
11. **Security:** Message from unauthorized user ID → ignored silently
12. **Error recovery:** Unintelligible voice message → friendly error, bot continues working
13. **Docker:** Container starts, persists data across restarts, logs accessible

---

## Future Extensions (DO NOT BUILD NOW)

These are documented for awareness but should NOT be included in MVP:

- Web dashboard for stats/charts (Phase 2)
- Custom categories via voice command
- Budget alerts ("you've spent €50 on cigarettes this month")
- Receipt photo OCR
- Multi-currency conversion
- Recurring expense auto-logging
- MCP server integration with Open WebUI
- n8n workflow integration
- CSV import from existing expense data
- Daily/weekly auto-summary messages

---

## Summary of Non-Negotiable Rules

1. **Use Groq APIs only** — no OpenAI, no Anthropic API calls, no paid services
2. **SQLite only** — no PostgreSQL, no cloud database
3. **Docker deployment** — must work with docker-compose on Hetzner
4. **No raw SQL from Llama** — parameter extraction + predefined templates only
5. **ALLOWED_USER_IDS check** — on every incoming message
6. **Async throughout** — aiosqlite, async openai client, async telegram bot
7. **Persist database via Docker volume** — never lose data
8. **Environment variables for all secrets** — never hardcode
9. **EUR as default currency** — user is in Europe
10. **12 categories exactly** — do not add/remove without user request
