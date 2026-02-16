"""Formatting utilities for bot responses."""
from datetime import datetime
from typing import Dict, List
import csv
from io import StringIO


def format_log_confirmation(expense: dict, raw_transcript: str = None, show_debug: bool = True) -> str:
    """
    Format expense logging confirmation message.

    Args:
        expense: Dict with expense details
        raw_transcript: Original transcribed text
        show_debug: Whether to show debug info

    Returns:
        Formatted confirmation message
    """
    amount = expense["amount"]
    currency = expense["currency"]
    category = expense["category"]
    description = expense["description"]
    created_at = expense["created_at"]
    expense_id = expense.get("id")

    # Format currency symbol
    currency_symbol = "€" if currency == "EUR" else currency

    # Format datetime
    date_str = created_at.strftime("%d %b %Y, %H:%M")

    message = f"✓ {currency_symbol}{amount:.2f} — {category} — {description}\n   {date_str}"

    # Add debug info if requested
    if show_debug:
        message += f"\n   ID: #{expense_id}"
        if raw_transcript:
            message += f'\n   📝 Heard: "{raw_transcript}"'

    return message


def format_sum_query(result: dict, language: str = "en") -> str:
    """Format sum query result."""
    total = result["total"]
    category = result["category"]
    period = result["period"].replace("_", " ").title()

    currency_symbol = "€"

    if language == "sk":
        return f"📊 {category} — {period}\n   Spolu: {currency_symbol}{total:.2f}"
    else:
        return f"📊 {category} — {period}\n   Total: {currency_symbol}{total:.2f}"


def format_count_query(result: dict, language: str = "en") -> str:
    """Format count query result."""
    count = result["count"]
    category = result["category"]
    period = result["period"].replace("_", " ").title()

    if language == "sk":
        return f"📊 {category} — {period}\n   Počet: {count} výdavkov"
    else:
        return f"📊 {category} — {period}\n   Count: {count} expenses"


def format_average_query(result: dict, language: str = "en") -> str:
    """Format average query result."""
    average = result["average"]
    count = result["count"]
    category = result["category"]
    period = result["period"].replace("_", " ").title()

    currency_symbol = "€"

    if language == "sk":
        return f"📊 {category} — {period}\n   Priemer: {currency_symbol}{average:.2f}\n   Počet: {count} výdavkov"
    else:
        return f"📊 {category} — {period}\n   Average: {currency_symbol}{average:.2f}/expense\n   Count: {count} expenses"


def format_list_query(result: dict, language: str = "en") -> str:
    """Format list query result."""
    expenses = result["expenses"]
    count = result["count"]
    category = result["category"]
    period = result["period"].replace("_", " ").title()

    currency_symbol = "€"

    if count == 0:
        if language == "sk":
            return f"📊 {category} — {period}\n   Žiadne výdavky"
        else:
            return f"📊 {category} — {period}\n   No expenses found"

    # Build list
    lines = [f"📊 {category} — {period}\n"]

    for exp in expenses:
        date_str = datetime.fromisoformat(exp["created_at"]).strftime("%d %b, %H:%M")
        lines.append(
            f"   • {currency_symbol}{exp['amount']:.2f} — {exp['category']} — {exp['description']}\n"
            f"      {date_str}"
        )

    return "\n".join(lines)


def format_top_categories_query(result: dict, language: str = "en") -> str:
    """Format top categories query result."""
    categories = result["categories"]
    total = result["total"]
    period = result["period"].replace("_", " ").title()

    currency_symbol = "€"

    if not categories:
        if language == "sk":
            return f"📊 Top Kategórie — {period}\n   Žiadne výdavky"
        else:
            return f"📊 Top Categories — {period}\n   No expenses found"

    # Build list
    if language == "sk":
        lines = [f"📊 Top Kategórie — {period}"]
    else:
        lines = [f"📊 Top Categories — {period}"]

    for i, cat in enumerate(categories, 1):
        lines.append(
            f"   {i}. {cat['category']}: {currency_symbol}{cat['total']:.2f} ({cat['count']} výdavkov)" if language == "sk"
            else f"   {i}. {cat['category']}: {currency_symbol}{cat['total']:.2f} ({cat['count']} expenses)"
        )

    if language == "sk":
        lines.append(f"   Spolu: {currency_symbol}{total:.2f}")
    else:
        lines.append(f"   Total: {currency_symbol}{total:.2f}")

    return "\n".join(lines)


def format_query_result(result: dict, language: str = "en") -> str:
    """
    Format query result based on query type.

    Args:
        result: Query result dict
        language: Response language (en or sk)

    Returns:
        Formatted message
    """
    query_type = result["query_type"]

    if query_type == "sum":
        return format_sum_query(result, language)
    elif query_type == "count":
        return format_count_query(result, language)
    elif query_type == "average":
        return format_average_query(result, language)
    elif query_type == "list":
        return format_list_query(result, language)
    elif query_type == "top_categories":
        return format_top_categories_query(result, language)
    else:
        return "Query result (unknown format)"


def generate_csv(expenses: List[dict]) -> str:
    """
    Generate CSV content from expenses list.

    Args:
        expenses: List of expense dicts

    Returns:
        CSV content as string
    """
    output = StringIO()
    if not expenses:
        return ""

    # CSV headers
    fieldnames = ["id", "amount", "currency", "category", "description", "created_at", "language", "raw_transcript"]
    writer = csv.DictWriter(output, fieldnames=fieldnames)

    writer.writeheader()
    for expense in expenses:
        # Write only the fields we want
        row = {key: expense.get(key, "") for key in fieldnames}
        writer.writerow(row)

    return output.getvalue()
