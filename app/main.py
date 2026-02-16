"""Voice Expense Tracker - Main Application Entry Point."""
import logging
import sys
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from app.config import settings
from app.database.connection import db
from app.bot.handlers import (
    start_command,
    help_command,
    today_command,
    week_command,
    weekly_command,
    month_command,
    last_command,
    delete_command,
    export_command,
    verify_command,
    voice_handler,
    text_handler
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


async def post_init(application: Application):
    """Initialize database after bot starts."""
    logger.info("Initializing database...")
    await db.connect()
    logger.info("Database initialized successfully")


async def post_shutdown(application: Application):
    """Cleanup on shutdown."""
    logger.info("Shutting down...")
    await db.close()
    logger.info("Shutdown complete")


def main():
    """Main application entry point."""
    logger.info("Starting Voice Expense Tracker...")
    logger.info(f"Allowed user IDs: {settings.allowed_user_ids_list}")

    # Create the Application
    application = (
        Application.builder()
        .token(settings.TELEGRAM_BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # Register command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("today", today_command))
    application.add_handler(CommandHandler("week", week_command))
    application.add_handler(CommandHandler("weekly", weekly_command))
    application.add_handler(CommandHandler("month", month_command))
    application.add_handler(CommandHandler("last", last_command))
    application.add_handler(CommandHandler("delete", delete_command))
    application.add_handler(CommandHandler("export", export_command))
    application.add_handler(CommandHandler("verify", verify_command))

    # Register message handlers
    application.add_handler(MessageHandler(filters.VOICE, voice_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    logger.info("Bot handlers registered")
    logger.info("Starting bot polling...")

    # Run the bot
    application.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)
