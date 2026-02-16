# Voice Expense Tracker

A voice-first personal expense tracker using Telegram Bot, Groq AI APIs (Whisper + Llama), and SQLite database. Track expenses by speaking into your phone in English or Slovak.

## Features

- 🎤 **Voice input** - Just speak your expense, no typing needed
- 🤖 **AI-powered** - Understands natural language (English & Slovak)
- 💾 **SQLite storage** - All data stored locally
- 📊 **Smart queries** - Ask questions about your spending
- 🐳 **Docker ready** - Deploy easily to any server
- 💰 **Zero cost** - Uses free tier Groq APIs

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Telegram account
- Groq API key (free tier)
- Telegram bot token

### 2. Get API Keys

**Telegram Bot:**
1. Open Telegram and message [@BotFather](https://t.me/botfather)
2. Send `/newbot` and follow instructions
3. Copy your bot token

**Groq API:**
1. Visit [console.groq.com](https://console.groq.com)
2. Sign up for free
3. Generate an API key

**Your Telegram User ID:**
1. Message [@userinfobot](https://t.me/userinfobot) on Telegram
2. Copy your numeric user ID

### 3. Local Development

```bash
# Clone the repository
cd expense-tracker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env and add your API keys and user ID

# Run the bot
python -m app.main
```

### 4. Docker Deployment (Hetzner)

```bash
# On your server, clone the repo
git clone <your-repo-url>
cd expense-tracker

# Create .env file with your credentials
nano .env
# Add TELEGRAM_BOT_TOKEN, GROQ_API_KEY, and ALLOWED_USER_IDS

# Build and run with Docker
docker-compose up -d --build

# View logs
docker-compose logs -f expense-tracker

# Stop the bot
docker-compose down
```

## Usage

### Logging Expenses

**Voice messages (recommended):**
- "3 euros cigarettes"
- "coffee 2.50"
- "taxi 15 euros"
- "káva dva eurá" (Slovak)

**Text messages:**
- Type the same phrases as above

### Querying Expenses

**Voice or text - flexible date queries:**

**Recent periods:**
- "how much today?"
- "expenses yesterday"
- "how much this week?"
- "last week total"
- "this month expenses"
- "last month total"

**Specific months (any month, any year):**
- "how much in march?" (current year)
- "expenses for march 2024"
- "show january expenses"
- "total for december 2023"

**Year queries:**
- "how much this year?"
- "expenses for last year"
- "total for 2023"

**Category-specific:**
- "how much on cigarettes this month?"
- "cigarettes last year"
- "transport in march"

**Top categories:**
- "top categories this month"
- "top spending last year"

**List expenses:**
- "show last 5 expenses"
- "list march expenses"

### Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message and instructions |
| `/help` | Show example phrases |
| `/today` | Today's expense summary |
| `/week` | This week's summary |
| `/month` | This month's summary |
| `/last` | Show last 5 expenses |
| `/delete` | Delete most recent expense |
| `/export` | Download all expenses as CSV |

## Categories

The system uses 12 predefined categories:

1. Food & Drinks
2. Transport
3. Cigarettes
4. Subscriptions
5. Shopping
6. Entertainment
7. Housing
8. Health
9. Education
10. Travel
11. Gifts
12. Other

The AI automatically selects the most appropriate category based on your description.

## Database Schema

The SQLite database automatically extracts date components for fast querying:

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | Auto-increment ID |
| `amount` | REAL | Expense amount |
| `currency` | TEXT | Currency code (EUR) |
| `category` | TEXT | One of 12 categories |
| `description` | TEXT | What you spent on |
| `created_at` | TIMESTAMP | Full timestamp |
| `language` | TEXT | en or sk |
| `raw_transcript` | TEXT | Original voice text |
| **`created_date`** | TEXT (GENERATED) | **YYYY-MM-DD format** |
| **`year`** | INTEGER (GENERATED) | **Year (2024, 2025, etc.)** |
| **`month`** | INTEGER (GENERATED) | **Month (1-12)** |
| **`week`** | INTEGER (GENERATED) | **Week number** |
| **`day_of_week`** | INTEGER (GENERATED) | **Day (0=Sun, 6=Sat)** |

**Why this is powerful:**
- ✅ Query ANY month backwards: "march 2024", "june 2022"
- ✅ Compare months: "march 2024 vs march 2025"
- ✅ Year totals: "all expenses in 2024"
- ✅ Fast indexed lookups on year/month combinations

## Project Structure

```
expense-tracker/
├── app/
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration and settings
│   ├── bot/
│   │   └── handlers.py      # Telegram bot handlers
│   ├── services/
│   │   ├── transcription.py # Groq Whisper integration
│   │   ├── ai_parser.py     # Groq Llama integration
│   │   └── expense.py       # Business logic
│   ├── database/
│   │   ├── connection.py    # Database connection
│   │   ├── models.py        # Schema definition
│   │   └── queries.py       # Query templates
│   └── utils/
│       ├── formatting.py    # Response formatting
│       └── date_utils.py    # Date calculation utilities
├── data/                     # SQLite database location
├── scripts/                  # Helper scripts
│   ├── deploy.sh            # Deploy to server
│   ├── backup.sh            # Backup database
│   └── test-api.sh          # Test API credentials
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Security

**IMPORTANT:** The bot only processes messages from authorized Telegram user IDs specified in `ALLOWED_USER_IDS` environment variable. Anyone else will be silently ignored.

Make sure to:
1. Set your Telegram user ID in `.env`
2. Never commit `.env` to git
3. Keep your API keys secret

## Tech Stack

- **Python 3.11+** - Async throughout
- **FastAPI** - Web framework (currently just for structure, can add web dashboard later)
- **python-telegram-bot v20+** - Telegram integration
- **Groq API** - Whisper (transcription) + Llama (AI parsing)
- **SQLite + aiosqlite** - Async database
- **Docker** - Containerization

## API Usage

The bot uses Groq's free tier:
- **Whisper Large v3 Turbo** - ~216x real-time speed
- **Llama 3.3 70B Versatile** - Excellent at structured extraction
- **Free limits** - ~14,400 requests/day (you'll use ~20/day)

## Troubleshooting

**Bot doesn't respond:**
- Check your Telegram user ID is in `ALLOWED_USER_IDS`
- Check bot logs: `docker-compose logs -f expense-tracker`
- Verify API keys are correct in `.env`

**Transcription errors:**
- Speak clearly and at normal pace
- Try text input as fallback
- Check Groq API status

**Wrong category assigned:**
- Be specific in your description
- Example: "coffee" → Food & Drinks, "coffee maker" → Shopping

**Database issues:**
- Ensure `data/` directory exists and is writable
- Database persists in Docker volume at `./data:/app/data`

## Development

Run tests:
```bash
# TODO: Add tests
pytest tests/
```

Check logs:
```bash
# Local
tail -f app.log

# Docker
docker-compose logs -f
```

## Future Improvements

- Web dashboard for visualization
- Budget alerts
- Receipt photo OCR
- Multi-currency support
- Recurring expense tracking
- Daily/weekly summaries
- MCP server integration

## License

Personal project - use freely.

## Support

For issues or questions, check the logs first. Most problems are due to:
1. Missing or incorrect API keys
2. User ID not in ALLOWED_USER_IDS
3. Network issues with Groq API

---

Built with ❤️ using Groq AI and Telegram
