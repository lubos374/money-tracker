#!/bin/bash
# Deploy to Hetzner server

set -e

echo "🚀 Deploying Voice Expense Tracker to Hetzner"
echo "=============================================="
echo ""

# Configuration
read -p "Enter server address (e.g., user@your-server.com): " SERVER
read -p "Enter deployment directory on server (default: ~/expense-tracker): " DEPLOY_DIR
DEPLOY_DIR=${DEPLOY_DIR:-~/expense-tracker}

echo ""
echo "📦 Preparing deployment..."

# Create temporary archive excluding unnecessary files
tar -czf expense-tracker.tar.gz \
    --exclude='.git' \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='data/*.db' \
    --exclude='.DS_Store' \
    .

echo "✓ Archive created"

echo ""
echo "📤 Uploading to server..."
scp expense-tracker.tar.gz $SERVER:/tmp/

echo ""
echo "🔧 Deploying on server..."
ssh $SERVER << ENDSSH
    set -e

    # Create deployment directory
    mkdir -p $DEPLOY_DIR

    # Extract files
    cd $DEPLOY_DIR
    tar -xzf /tmp/expense-tracker.tar.gz
    rm /tmp/expense-tracker.tar.gz

    # Check if .env exists
    if [ ! -f .env ]; then
        echo "⚠️  .env file not found on server!"
        echo "Creating from template..."
        cp .env.example .env
        echo ""
        echo "❌ Please edit .env on the server with your API keys before starting the bot"
        exit 1
    fi

    # Build and restart Docker container
    echo "🐳 Building Docker image..."
    docker-compose build

    echo "🔄 Restarting container..."
    docker-compose down
    docker-compose up -d

    echo ""
    echo "✅ Deployment complete!"
    echo ""
    echo "View logs with: docker-compose logs -f expense-tracker"
ENDSSH

# Cleanup
rm expense-tracker.tar.gz

echo ""
echo "✅ Deployment successful!"
echo ""
echo "SSH to server: ssh $SERVER"
echo "View logs: ssh $SERVER 'cd $DEPLOY_DIR && docker-compose logs -f'"
