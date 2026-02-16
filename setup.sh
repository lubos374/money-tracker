#!/bin/bash
# Voice Expense Tracker - Quick Setup Script

set -e

echo "🚀 Voice Expense Tracker - Setup Script"
echo "========================================"
echo ""

# Check if .env exists
if [ -f .env ]; then
    echo "✓ .env file already exists"
else
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your API keys:"
    echo "   - TELEGRAM_BOT_TOKEN"
    echo "   - GROQ_API_KEY"
    echo "   - ALLOWED_USER_IDS"
    echo ""
    read -p "Press Enter to open .env in nano (or Ctrl+C to edit manually later)..."
    nano .env || true
fi

echo ""
echo "🔧 Setup Options:"
echo "1) Local Development (Python venv)"
echo "2) Docker Deployment"
echo "3) Skip (I'll do it manually)"
echo ""
read -p "Choose option (1-3): " choice

case $choice in
    1)
        echo ""
        echo "📦 Setting up local development environment..."

        # Check if venv exists
        if [ -d "venv" ]; then
            echo "✓ Virtual environment already exists"
        else
            echo "Creating virtual environment..."
            python3 -m venv venv
        fi

        echo "Activating virtual environment..."
        source venv/bin/activate

        echo "Installing dependencies..."
        pip install --upgrade pip
        pip install -r requirements.txt

        echo ""
        echo "✅ Setup complete!"
        echo ""
        echo "To run the bot:"
        echo "  source venv/bin/activate"
        echo "  python -m app.main"
        ;;

    2)
        echo ""
        echo "🐳 Setting up Docker deployment..."

        # Check if Docker is installed
        if ! command -v docker &> /dev/null; then
            echo "❌ Docker is not installed. Please install Docker first."
            exit 1
        fi

        echo "Building Docker image..."
        docker-compose build

        echo ""
        echo "✅ Setup complete!"
        echo ""
        echo "To run the bot:"
        echo "  docker-compose up -d"
        echo ""
        echo "To view logs:"
        echo "  docker-compose logs -f expense-tracker"
        echo ""
        echo "To stop the bot:"
        echo "  docker-compose down"
        ;;

    3)
        echo ""
        echo "✅ Skipping automated setup"
        echo ""
        echo "Manual setup instructions:"
        echo "1. Edit .env with your API keys"
        echo "2. For local: python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
        echo "3. For Docker: docker-compose up -d --build"
        ;;

    *)
        echo "Invalid option"
        exit 1
        ;;
esac

echo ""
echo "📚 Quick Reference:"
echo "  README.md - Full documentation"
echo "  .env - Configuration file"
echo "  docker-compose logs -f - View logs"
echo ""
echo "Need help getting API keys?"
echo "  Telegram: Message @BotFather on Telegram"
echo "  Groq: Visit https://console.groq.com"
echo "  User ID: Message @userinfobot on Telegram"
echo ""
echo "Happy tracking! 💰"
