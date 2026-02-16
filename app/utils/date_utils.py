"""Date calculation utilities - reliable date math."""
from datetime import datetime, timedelta
from typing import Tuple, Optional
import calendar


def get_date_range(period: str, month: Optional[int] = None, year: Optional[int] = None) -> Tuple[str, str]:
    """
    Calculate date range based on period identifier.

    Args:
        period: Period identifier (today, yesterday, this_week, last_week, this_month, last_month,
                this_year, last_year, specific_month)
        month: Month number (1-12) for specific_month period
        year: Year for specific_month period

    Returns:
        Tuple of (start_date, end_date) in YYYY-MM-DD format
    """
    now = datetime.now()
    today = now.date()

    # Today
    if period == "today":
        return (str(today), str(today))

    # Yesterday
    elif period == "yesterday":
        yesterday = today - timedelta(days=1)
        return (str(yesterday), str(yesterday))

    # This week (Monday to today)
    elif period == "this_week":
        week_start = today - timedelta(days=today.weekday())  # Monday
        return (str(week_start), str(today))

    # Last week (Monday to Sunday of previous week)
    elif period == "last_week":
        days_since_monday = today.weekday()
        last_monday = today - timedelta(days=days_since_monday + 7)
        last_sunday = last_monday + timedelta(days=6)
        return (str(last_monday), str(last_sunday))

    # This month (1st to today)
    elif period == "this_month":
        month_start = today.replace(day=1)
        return (str(month_start), str(today))

    # Last month (full month)
    elif period == "last_month":
        # First day of current month
        first_this_month = today.replace(day=1)
        # Last day of previous month
        last_day_prev_month = first_this_month - timedelta(days=1)
        # First day of previous month
        first_day_prev_month = last_day_prev_month.replace(day=1)
        return (str(first_day_prev_month), str(last_day_prev_month))

    # This year (Jan 1 to today)
    elif period == "this_year":
        year_start = today.replace(month=1, day=1)
        return (str(year_start), str(today))

    # Last year (full year)
    elif period == "last_year":
        prev_year = today.year - 1
        year_start = datetime(prev_year, 1, 1).date()
        year_end = datetime(prev_year, 12, 31).date()
        return (str(year_start), str(year_end))

    # Last 7 days (including today)
    elif period == "last_7_days":
        week_ago = today - timedelta(days=6)
        return (str(week_ago), str(today))

    # Last 30 days (including today)
    elif period == "last_30_days":
        month_ago = today - timedelta(days=29)
        return (str(month_ago), str(today))

    # Specific month
    elif period == "specific_month":
        if not month or not year:
            raise ValueError("Month and year required for specific_month period")

        # Validate month
        if not 1 <= month <= 12:
            raise ValueError(f"Invalid month: {month}")

        # First day of the month
        start_date = datetime(year, month, 1).date()

        # Last day of the month
        last_day = calendar.monthrange(year, month)[1]
        end_date = datetime(year, month, last_day).date()

        return (str(start_date), str(end_date))

    # Default to all time
    else:
        return ("1970-01-01", str(today))


def parse_month_name(month_name: str) -> Optional[int]:
    """
    Convert month name to month number.

    Args:
        month_name: Month name (english or slovak)

    Returns:
        Month number (1-12) or None if not recognized
    """
    month_map = {
        # English
        "january": 1, "february": 2, "march": 3, "april": 4,
        "may": 5, "june": 6, "july": 7, "august": 8,
        "september": 9, "october": 10, "november": 11, "december": 12,
        # Short forms
        "jan": 1, "feb": 2, "mar": 3, "apr": 4,
        "jun": 6, "jul": 7, "aug": 8,
        "sep": 9, "oct": 10, "nov": 11, "dec": 12,
        # Slovak
        "január": 1, "januára": 1,
        "február": 2, "februára": 2,
        "marec": 3, "marca": 3,
        "apríl": 4, "apríla": 4,
        "máj": 5, "mája": 5,
        "jún": 6, "júna": 6,
        "júl": 7, "júla": 7,
        "august": 8, "augusta": 8,
        "september": 9, "septembra": 9,
        "október": 10, "októbra": 10,
        "november": 11, "novembra": 11,
        "december": 12, "decembra": 12,
    }

    return month_map.get(month_name.lower())


def get_period_description(period: str, month: Optional[int] = None, year: Optional[int] = None) -> str:
    """
    Get human-readable description of period.

    Args:
        period: Period identifier
        month: Month number for specific_month
        year: Year for specific_month

    Returns:
        Human-readable period description
    """
    now = datetime.now()

    descriptions = {
        "today": "Today",
        "yesterday": "Yesterday",
        "this_week": "This Week",
        "last_week": "Last Week",
        "this_month": "This Month",
        "last_month": "Last Month",
        "this_year": "This Year",
        "last_year": "Last Year",
        "last_7_days": "Last 7 Days",
        "last_30_days": "Last 30 Days",
    }

    if period == "specific_month" and month and year:
        month_names = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        return f"{month_names[month - 1]} {year}"

    return descriptions.get(period, "Custom Period")
