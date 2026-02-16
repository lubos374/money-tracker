"""Telegram bot message handlers."""
import logging
from io import BytesIO
from telegram import Update
from telegram.ext import ContextTypes
from app.config import settings
from app.services.transcription import transcribe_audio
from app.services.ai_parser import parse_intent, validate_log_intent, validate_query_intent
from app.services.expense import log_expense, query_expenses, delete_last_expense, export_expenses
from app.utils.formatting import format_log_confirmation, format_query_result, generate_csv

logger = logging.getLogger(__name__)


def is_authorized(user_id: int) -> bool:
    """Check if user is authorized to use the bot."""
    return user_id in settings.allowed_user_ids_list


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        logger.warning(f"Unauthorized access attempt from user {user_id}")
        return

    welcome_message = """👋 Welcome to Voice Expense Tracker!

I help you track expenses using voice or text messages.

**How to log expenses:**
🎤 Voice: "3 euros cigarettes"
💬 Text: "coffee 2.50"

**How to query:**
🎤 Voice: "how much on cigarettes this month?"
💬 Text: "show last 5 expenses"

**Commands:**
/help - Show examples
/today - Today's summary
/week - This week's summary
/weekly - Last 7 days summary
/month - This month's summary
/last - Show last 5 expenses
/delete - Delete most recent expense
/export - Export all data as CSV

Just start talking or typing! 🎯"""

    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    help_message = """📚 **Example Phrases**

**Logging expenses:**
• "3 euros cigarettes"
• "coffee 2.50"
• "taxi 15 euros"
• "grabbed lunch for 8.50"
• "Netflix subscription 10 euros"
• "káva dva eurá" (Slovak)

**Querying expenses:**
• "how much today?" / "last week total"
• "expenses for march" / "march 2024"
• "last month total" / "last year total"
• "cigarettes this month" / "cigarettes last year"
• "top categories last year"
• "show last 5 expenses"
• "koľko som minul tento mesiac" (Slovak)

**Quick commands:**
/today - Today's expenses
/week - This week (Monday to now)
/weekly - Last 7 days
/month - This month
/last - Last 5 expenses
/delete - Remove last expense
/export - Download CSV

I understand both English and Slovak! 🇬🇧🇸🇰"""

    await update.message.reply_text(help_message)


async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /today command - show today's summary."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        result = await query_expenses("sum", None, "today")
        count_result = await query_expenses("count", None, "today")

        message = f"📊 Today's Expenses\n   Total: €{result['total']:.2f}\n   Count: {count_result['count']} expenses"
        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Today command failed: {e}")
        await update.message.reply_text("❌ Failed to get today's summary. Please try again.")


async def week_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /week command - show this week's summary."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        result = await query_expenses("sum", None, "this_week")
        count_result = await query_expenses("count", None, "this_week")

        message = f"📊 This Week's Expenses\n   Total: €{result['total']:.2f}\n   Count: {count_result['count']} expenses"
        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Week command failed: {e}")
        await update.message.reply_text("❌ Failed to get this week's summary. Please try again.")


async def weekly_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /weekly command - show last 7 days summary."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        result = await query_expenses("sum", None, "last_7_days")
        count_result = await query_expenses("count", None, "last_7_days")
        top_cats = await query_expenses("top_categories", None, "last_7_days", limit=3)

        message = f"📊 Last 7 Days\n   Total: €{result['total']:.2f}\n   Count: {count_result['count']} expenses\n"

        # Add top categories if any
        if top_cats['categories']:
            message += "\n   Top categories:\n"
            for cat in top_cats['categories']:
                message += f"   • {cat['category']}: €{cat['total']:.2f}\n"

        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Weekly command failed: {e}")
        await update.message.reply_text("❌ Failed to get weekly summary. Please try again.")


async def month_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /month command - show this month's summary."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        result = await query_expenses("sum", None, "this_month")
        count_result = await query_expenses("count", None, "this_month")

        message = f"📊 This Month's Expenses\n   Total: €{result['total']:.2f}\n   Count: {count_result['count']} expenses"
        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Month command failed: {e}")
        await update.message.reply_text("❌ Failed to get this month's summary. Please try again.")


async def last_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /last command - show last 5 expenses."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        # Use this_year to get recent expenses
        result = await query_expenses("list", None, "this_year", limit=5)
        message = format_query_result(result, "en")
        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Last command failed: {e}")
        await update.message.reply_text("❌ Failed to get recent expenses. Please try again.")


async def delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /delete command - delete most recent expense."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        deleted = await delete_last_expense()

        if deleted:
            await update.message.reply_text("✓ Deleted the most recent expense")
        else:
            await update.message.reply_text("No expenses to delete")

    except Exception as e:
        logger.error(f"Delete command failed: {e}")
        await update.message.reply_text("❌ Failed to delete expense. Please try again.")


async def export_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /export command - export all expenses as CSV."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        expenses = await export_expenses()

        if not expenses:
            await update.message.reply_text("No expenses to export")
            return

        csv_content = generate_csv(expenses)
        csv_file = BytesIO(csv_content.encode('utf-8'))
        csv_file.name = "expenses.csv"

        await update.message.reply_document(
            document=csv_file,
            filename="expenses.csv",
            caption=f"📊 Exported {len(expenses)} expenses"
        )

    except Exception as e:
        logger.error(f"Export command failed: {e}")
        await update.message.reply_text("❌ Failed to export expenses. Please try again.")


async def verify_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /verify command - show last expense with full details."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        return

    try:
        from app.database.connection import db

        # Get last expense
        query = "SELECT * FROM expenses ORDER BY created_at DESC LIMIT 1"
        result = await db.fetch_one(query, ())

        if not result:
            await update.message.reply_text("📭 No expenses in database yet")
            return

        # Format detailed view
        expense = dict(result)
        message = f"""🔍 Last Expense (Full Details)

ID: #{expense['id']}
Amount: €{expense['amount']:.2f}
Currency: {expense['currency']}
Category: {expense['category']}
Description: {expense['description']}
Date: {expense['created_at']}
Language: {expense['language']}

📝 What you said:
"{expense['raw_transcript']}"

Database fields:
• Year: {expense.get('year', 'N/A')}
• Month: {expense.get('month', 'N/A')}
• Week: {expense.get('week', 'N/A')}
• Day of week: {expense.get('day_of_week', 'N/A')}
"""

        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Verify command failed: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Verify failed: {str(e)}")


async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle voice messages."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        logger.warning(f"Unauthorized voice message from user {user_id}")
        return

    try:
        # Download voice file
        voice = update.message.voice
        voice_file = await voice.get_file()
        voice_bytes = await voice_file.download_as_bytearray()

        logger.info(f"Received voice message from user {user_id}, size: {len(voice_bytes)} bytes")

        # Transcribe
        text = await transcribe_audio(bytes(voice_bytes), "voice.ogg")

        # Process the text (same as text handler)
        await process_text(update, text)

    except Exception as e:
        logger.error(f"Voice handling failed: {e}", exc_info=True)
        await update.message.reply_text(
            f"❌ Voice Processing Error\n\n"
            f"Error: {str(e)}\n\n"
            f"Try:\n"
            f"• Send voice again\n"
            f"• Type instead: '3 euros cigarettes'\n"
            f"• /verify to check if anything was saved"
        )


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages."""
    user_id = update.effective_user.id

    if not is_authorized(user_id):
        logger.warning(f"Unauthorized text message from user {user_id}")
        return

    text = update.message.text
    await process_text(update, text)


async def process_text(update: Update, text: str):
    """
    Process transcribed or typed text through AI pipeline.

    Args:
        update: Telegram update object
        text: Text to process
    """
    try:
        # Parse intent
        parsed = await parse_intent(text)
        intent = parsed.get("intent")

        if intent == "log":
            # Validate and log expense
            expense_data = validate_log_intent(parsed)
            expense = await log_expense(
                amount=expense_data["amount"],
                currency=expense_data["currency"],
                category=expense_data["category"],
                description=expense_data["description"],
                language=expense_data["language"],
                raw_transcript=text
            )

            # Send confirmation with debug info
            confirmation = format_log_confirmation(expense, raw_transcript=text, show_debug=True)
            await update.message.reply_text(confirmation)

        elif intent == "query":
            # Validate and execute query
            query_data = validate_query_intent(parsed)
            result = await query_expenses(
                query_type=query_data["query_type"],
                category=query_data["category"],
                period=query_data["period"],
                month=query_data["month"],
                year=query_data["year"],
                limit=query_data["limit"]
            )

            # Format and send result
            response = format_query_result(result, query_data["response_language"])
            await update.message.reply_text(response)

        else:
            await update.message.reply_text(
                "I'm not sure what you want to do. Try:\n"
                "• '3 euros coffee' to log an expense\n"
                "• 'how much this month?' to query expenses\n"
                "• /help for more examples"
            )

    except Exception as e:
        logger.error(f"Text processing failed: {e}", exc_info=True)

        # Show detailed error in debug mode
        error_msg = f"❌ Processing Error\n\n"
        error_msg += f"What you said: \"{text}\"\n\n"
        error_msg += f"Error: {str(e)}\n\n"
        error_msg += "Try:\n"
        error_msg += "• '3 euros cigarettes'\n"
        error_msg += "• 'how much this month?'\n"
        error_msg += "• /help for examples\n"
        error_msg += "• /verify to check last expense"

        await update.message.reply_text(error_msg)
