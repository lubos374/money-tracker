"""Tests for query template functionality."""
import pytest
from datetime import datetime, timedelta
from app.database.queries import get_date_range, build_conditions, QueryTemplates


class TestDateRange:
    """Test date range calculation."""

    def test_today(self):
        """Test today date range."""
        start, end = get_date_range("today")
        today = datetime.now().date()

        assert start == str(today)
        assert end == str(today)

    def test_yesterday(self):
        """Test yesterday date range."""
        start, end = get_date_range("yesterday")
        yesterday = (datetime.now() - timedelta(days=1)).date()

        assert start == str(yesterday)
        assert end == str(yesterday)

    def test_this_week(self):
        """Test this week date range."""
        start, end = get_date_range("this_week")
        now = datetime.now()
        week_start = (now - timedelta(days=now.weekday())).date()

        assert start == str(week_start)
        assert end == str(now.date())

    def test_this_month(self):
        """Test this month date range."""
        start, end = get_date_range("this_month")
        now = datetime.now()
        month_start = now.replace(day=1).date()

        assert start == str(month_start)
        assert end == str(now.date())

    def test_custom_dates(self):
        """Test custom date range."""
        start, end = get_date_range("custom", "2024-01-01", "2024-12-31")

        assert start == "2024-01-01"
        assert end == "2024-12-31"


class TestBuildConditions:
    """Test SQL condition building."""

    def test_all_categories(self):
        """Test conditions for all categories."""
        conditions, params = build_conditions(None, "2024-01-01", "2024-12-31")

        assert "created_date >= ? AND created_date <= ?" in conditions
        assert len(params) == 2
        assert params[0] == "2024-01-01"
        assert params[1] == "2024-12-31"

    def test_specific_category(self):
        """Test conditions for specific category."""
        conditions, params = build_conditions("Cigarettes", "2024-01-01", "2024-12-31")

        assert "created_date >= ? AND created_date <= ?" in conditions
        assert "category = ?" in conditions
        assert len(params) == 3
        assert params[2] == "Cigarettes"

    def test_all_keyword_treated_as_none(self):
        """Test that 'all' is treated as no category filter."""
        conditions, params = build_conditions("all", "2024-01-01", "2024-12-31")

        # Should only have date conditions, no category
        assert len(params) == 2


class TestQueryTemplates:
    """Test query template generation."""

    def test_sum_query(self):
        """Test sum query template."""
        query, params = QueryTemplates.sum_query("Cigarettes", "2024-01-01", "2024-12-31")

        assert "SELECT COALESCE(SUM(amount), 0)" in query
        assert "FROM expenses WHERE" in query
        assert "Cigarettes" in params

    def test_count_query(self):
        """Test count query template."""
        query, params = QueryTemplates.count_query(None, "2024-01-01", "2024-12-31")

        assert "SELECT COUNT(*)" in query
        assert len(params) == 2

    def test_list_query_with_limit(self):
        """Test list query with limit."""
        query, params = QueryTemplates.list_query("Food & Drinks", "2024-01-01", "2024-12-31", limit=5)

        assert "SELECT *" in query
        assert "ORDER BY created_at DESC" in query
        assert "LIMIT ?" in query
        assert params[-1] == 5

    def test_top_categories_query(self):
        """Test top categories query."""
        query, params = QueryTemplates.top_categories_query("2024-01-01", "2024-12-31", limit=10)

        assert "GROUP BY category" in query
        assert "ORDER BY total DESC" in query
        assert params[-1] == 10

    def test_insert_expense(self):
        """Test insert expense query."""
        query, params = QueryTemplates.insert_expense(
            amount=3.5,
            currency="EUR",
            category="Cigarettes",
            description="cigarettes",
            language="en",
            raw_transcript="3 euros cigarettes"
        )

        assert "INSERT INTO expenses" in query
        assert len(params) == 6
        assert params[0] == 3.5
        assert params[2] == "Cigarettes"


# Note: These tests validate query template generation
# Actual database integration tests should be run separately with a test database
