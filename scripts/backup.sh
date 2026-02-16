#!/bin/bash
# Backup expense database

set -e

echo "💾 Voice Expense Tracker - Database Backup"
echo "==========================================="
echo ""

# Configuration
BACKUP_DIR="backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DB_FILE="data/expenses.db"

# Check if database exists
if [ ! -f "$DB_FILE" ]; then
    echo "❌ Database not found at $DB_FILE"
    exit 1
fi

# Create backup directory
mkdir -p $BACKUP_DIR

# Create backup
BACKUP_FILE="$BACKUP_DIR/expenses_backup_$TIMESTAMP.db"
cp "$DB_FILE" "$BACKUP_FILE"

echo "✓ Database backed up to: $BACKUP_FILE"

# Get database stats
if command -v sqlite3 &> /dev/null; then
    EXPENSE_COUNT=$(sqlite3 "$DB_FILE" "SELECT COUNT(*) FROM expenses;")
    echo "✓ Total expenses in database: $EXPENSE_COUNT"
fi

# Compress backup
gzip "$BACKUP_FILE"
echo "✓ Backup compressed: $BACKUP_FILE.gz"

# Keep only last 10 backups
echo ""
echo "🗑️  Cleaning old backups (keeping last 10)..."
ls -t $BACKUP_DIR/expenses_backup_*.db.gz | tail -n +11 | xargs -r rm
echo "✓ Cleanup complete"

echo ""
echo "✅ Backup successful!"
echo ""
echo "Backup location: $BACKUP_FILE.gz"
echo ""
echo "To restore:"
echo "  gunzip $BACKUP_FILE.gz"
echo "  cp $BACKUP_FILE data/expenses.db"
