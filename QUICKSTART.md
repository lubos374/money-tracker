# Quick Start Guide - Voice Expense Tracker

Get your expense tracker running in **5 minutes**.

## Prerequisites

- Python 3.11+
- Telegram account
- Groq API key (free)
- Telegram bot token

## Step 1: Get API Keys (2 minutes)

### Telegram Bot Token
```bash
# 1. Open Telegram, search for @BotFather
# 2. Send: /newbot
# 3. Follow instructions, name your bot
# 4. Copy the token (looks like: 123456789:ABCdef...)
```

### Groq API Key
```bash
# 1. Visit: https://console.groq.com
# 2. Sign up (free)
# 3. Go to API Keys section
# 4. Create new API key
# 5. Copy the key (starts with: gsk_...)
```

### Your Telegram User ID
```bash
# 1. In Telegram, search for @userinfobot
# 2. Send: /start
# 3. Copy your ID (numeric, like: 123456789)
```

## Step 2: Setup (2 minutes)

```bash
# Run the setup script
./setup.sh

# It will:
# 1. Create .env file
# 2. Ask for your API keys
# 3. Set up virtual environment (option 1) or Docker (option 2)
```

**OR manually:**

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env

# Add:
# TELEGRAM_BOT_TOKEN=your_bot_token_here
# GROQ_API_KEY=your_groq_key_here
# ALLOWED_USER_IDS=your_telegram_user_id
```

## Step 3: Run (1 minute)

### Option A: Local Development

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the bot
python -m app.main
```

### Option B: Docker

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f expense-tracker
```

## Step 4: Test (30 seconds)

Open Telegram, find your bot, and try:

**Commands:**
```
/start        → See welcome message
/help         → See examples
```

**Log expenses (voice or text):**
```
🎤 "3 euros cigarettes"
💬 "coffee 2.50"
🎤 "taxi 15 euros"
```

**Query expenses:**
```
🎤 "how much today?"
💬 "show last month"
🎤 "cigarettes this year"
```

## Verify It's Working

You should see:
1. ✅ Bot responds to `/start`
2. ✅ Voice messages are transcribed
3. ✅ Expenses are logged with confirmation
4. ✅ Queries return results

**Check logs:**
```bash
# Local
tail -f *.log  # if logging to file

# Docker
docker-compose logs -f
```

## Common Issues

**Bot doesn't respond:**
- Check your `ALLOWED_USER_IDS` matches your Telegram ID
- Verify bot token is correct
- Check logs for errors

**"Failed to transcribe":**
- Verify Groq API key is correct
- Check internet connection
- Run `./scripts/test-api.sh` to test credentials

**Database errors:**
- Ensure `data/` directory exists and is writable
- Check Docker volume permissions

## Next Steps

✅ **Working?** Great! Start tracking your expenses.

**Customize:**
- Edit categories in `app/config.py`
- Adjust system prompt in `app/services/ai_parser.py`
- Add more languages to month parsing

**Deploy to server:**
```bash
./scripts/deploy.sh
```

**Backup your data:**
```bash
./scripts/backup.sh
```

## Support

- 📖 Full docs: `README.md`
- 🔧 Setup help: `./setup.sh`
- 🧪 Test APIs: `./scripts/test-api.sh`
- 📊 Example queries: `/help` in bot

Happy tracking! 💰
