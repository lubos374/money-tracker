"""Expense business logic service."""
import logging
from datetime import datetime
from typing import Optional
from app.database.connection import db
from app.database.queries import QueryTemplates
from app.utils.date_utils import get_date_range, get_period_description

logger = logging.getLogger(__name__)


async def log_expense(amount: float, currency: str, category: str, description: str,
                     language: str, raw_transcript: str) -> dict:
    """
    Log a new expense to the database.

    Args:
        amount: Expense amount
        currency: Currency code (e.g., EUR)
        category: Expense category
        description: Expense description
        language: Language code (en or sk)
        raw_transcript: Original transcribed text

    Returns:
        Dict with logged expense details including ID and timestamp
    """
    try:
        query, params = QueryTemplates.insert_expense(
            amount, currency, category, description, language, raw_transcript
        )

        cursor = await db.execute(query, params)
        await db.commit()

        expense_id = cursor.lastrowid
        created_at = datetime.now()

        logger.info(f"Logged expense #{expense_id}: {currency} {amount} - {category}")

        return {
            "id": expense_id,
            "amount": amount,
            "currency": currency,
            "category": category,
            "description": description,
            "created_at": created_at,
            "language": language
        }

    except Exception as e:
        logger.error(f"Failed to log expense: {e}")
        raise Exception(f"Failed to log expense: {str(e)}")


async def query_expenses(query_type: str, category: Optional[str], period: str,
                        month: Optional[int] = None, year: Optional[int] = None,
                        limit: int = 10) -> dict:
    """
    Query expenses based on parameters.

    Args:
        query_type: Type of query (sum, count, list, average, top_categories)
        category: Category to filter (None for all)
        period: Period identifier (today, yesterday, this_week, last_month, etc.)
        month: Month number (1-12) for specific_month period
        year: Year for specific_month period
        limit: Number of results to return

    Returns:
        Dict with query results
    """
    try:
        # Calculate actual dates using utility function
        start_date, end_date = get_date_range(period, month, year)
        period_description = get_period_description(period, month, year)

        logger.debug(f"Query: type={query_type}, category={category}, period={period}, dates={start_date} to {end_date}")

        # Execute appropriate query
        if query_type == "sum":
            query, params = QueryTemplates.sum_query(category, start_date, end_date)
            result = await db.fetch_one(query, params)
            return {
                "query_type": "sum",
                "total": result["total"],
                "category": category or "All",
                "period": period_description or f"{start_date} to {end_date}",
                "start_date": start_date,
                "end_date": end_date
            }

        elif query_type == "count":
            query, params = QueryTemplates.count_query(category, start_date, end_date)
            result = await db.fetch_one(query, params)
            return {
                "query_type": "count",
                "count": result["count"],
                "category": category or "All",
                "period": period_description or f"{start_date} to {end_date}",
                "start_date": start_date,
                "end_date": end_date
            }

        elif query_type == "average":
            query, params = QueryTemplates.average_query(category, start_date, end_date)
            result = await db.fetch_one(query, params)
            # Also get count for context
            count_query, count_params = QueryTemplates.count_query(category, start_date, end_date)
            count_result = await db.fetch_one(count_query, count_params)
            return {
                "query_type": "average",
                "average": result["average"],
                "count": count_result["count"],
                "category": category or "All",
                "period": period_description or f"{start_date} to {end_date}",
                "start_date": start_date,
                "end_date": end_date
            }

        elif query_type == "list":
            query, params = QueryTemplates.list_query(category, start_date, end_date, limit)
            results = await db.fetch_all(query, params)
            expenses = [dict(row) for row in results]
            return {
                "query_type": "list",
                "expenses": expenses,
                "count": len(expenses),
                "category": category or "All",
                "period": period_description or f"{start_date} to {end_date}",
                "start_date": start_date,
                "end_date": end_date
            }

        elif query_type == "top_categories":
            query, params = QueryTemplates.top_categories_query(start_date, end_date, limit)
            results = await db.fetch_all(query, params)
            categories = [dict(row) for row in results]
            total = sum(cat["total"] for cat in categories)
            return {
                "query_type": "top_categories",
                "categories": categories,
                "total": total,
                "period": period_description or f"{start_date} to {end_date}",
                "start_date": start_date,
                "end_date": end_date
            }

        else:
            raise ValueError(f"Unknown query type: {query_type}")

    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise Exception(f"Failed to query expenses: {str(e)}")


async def delete_last_expense() -> bool:
    """
    Delete the most recent expense.

    Returns:
        True if deleted, False if no expenses exist
    """
    try:
        query, params = QueryTemplates.delete_last_expense()
        cursor = await db.execute(query, params)
        await db.commit()

        if cursor.rowcount > 0:
            logger.info("Deleted last expense")
            return True
        else:
            logger.info("No expenses to delete")
            return False

    except Exception as e:
        logger.error(f"Failed to delete expense: {e}")
        raise Exception(f"Failed to delete expense: {str(e)}")


async def export_expenses() -> list[dict]:
    """
    Export all expenses for CSV generation.

    Returns:
        List of all expenses
    """
    try:
        query, params = QueryTemplates.get_all_expenses()
        results = await db.fetch_all(query, params)
        expenses = [dict(row) for row in results]

        logger.info(f"Exported {len(expenses)} expenses")
        return expenses

    except Exception as e:
        logger.error(f"Failed to export expenses: {e}")
        raise Exception(f"Failed to export expenses: {str(e)}")
