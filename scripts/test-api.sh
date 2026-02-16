#!/bin/bash
# Test Groq API connectivity and credentials

set -e

echo "🔍 Voice Expense Tracker - API Test"
echo "===================================="
echo ""

# Load environment variables
if [ ! -f .env ]; then
    echo "❌ .env file not found"
    echo "Run setup.sh first"
    exit 1
fi

source .env

echo "Testing API credentials..."
echo ""

# Test Groq API
echo "1️⃣  Testing Groq API..."
GROQ_RESPONSE=$(curl -s -X POST "https://api.groq.com/openai/v1/chat/completions" \
  -H "Authorization: Bearer $GROQ_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama-3.3-70b-versatile",
    "messages": [{"role": "user", "content": "Say hello"}],
    "max_tokens": 10
  }')

if echo "$GROQ_RESPONSE" | grep -q "error"; then
    echo "❌ Groq API test failed"
    echo "$GROQ_RESPONSE" | python3 -m json.tool || echo "$GROQ_RESPONSE"
else
    echo "✅ Groq API is working!"
fi

echo ""
echo "2️⃣  Testing Telegram Bot Token..."

TELEGRAM_RESPONSE=$(curl -s "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getMe")

if echo "$TELEGRAM_RESPONSE" | grep -q '"ok":true'; then
    BOT_USERNAME=$(echo "$TELEGRAM_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['result']['username'])" 2>/dev/null || echo "unknown")
    echo "✅ Telegram Bot Token is valid!"
    echo "   Bot username: @$BOT_USERNAME"
else
    echo "❌ Telegram Bot Token test failed"
    echo "$TELEGRAM_RESPONSE" | python3 -m json.tool || echo "$TELEGRAM_RESPONSE"
fi

echo ""
echo "3️⃣  Configuration Check..."
echo "   ALLOWED_USER_IDS: $ALLOWED_USER_IDS"
echo "   DATABASE_PATH: $DATABASE_PATH"
echo "   DEFAULT_CURRENCY: $DEFAULT_CURRENCY"
echo ""

echo "✅ API test complete!"
echo ""
echo "If all tests passed, you're ready to run the bot:"
echo "  python -m app.main"
echo "  OR"
echo "  docker-compose up -d"
