"""Tests for AI parser functionality."""
import pytest
from app.services.ai_parser import validate_log_intent, validate_query_intent
from app.config import CATEGORIES


class TestLogIntentValidation:
    """Test LOG intent validation."""

    def test_valid_log_intent(self):
        """Test valid log intent validation."""
        parsed = {
            "intent": "log",
            "amount": 3.5,
            "currency": "EUR",
            "category": "Cigarettes",
            "description": "cigarettes",
            "language": "en"
        }

        result = validate_log_intent(parsed)

        assert result["amount"] == 3.5
        assert result["currency"] == "EUR"
        assert result["category"] == "Cigarettes"
        assert result["description"] == "cigarettes"
        assert result["language"] == "en"

    def test_invalid_category_defaults_to_other(self):
        """Test that invalid category defaults to Other."""
        parsed = {
            "intent": "log",
            "amount": 10.0,
            "currency": "EUR",
            "category": "InvalidCategory",
            "description": "something",
            "language": "en"
        }

        result = validate_log_intent(parsed)

        assert result["category"] == "Other"

    def test_missing_amount_defaults_to_zero(self):
        """Test that missing amount defaults to zero."""
        parsed = {
            "intent": "log",
            "currency": "EUR",
            "category": "Food & Drinks",
            "description": "coffee",
            "language": "en"
        }

        result = validate_log_intent(parsed)

        assert result["amount"] == 0.0


class TestQueryIntentValidation:
    """Test QUERY intent validation."""

    def test_valid_query_intent(self):
        """Test valid query intent validation."""
        parsed = {
            "intent": "query",
            "query_type": "sum",
            "category": "Cigarettes",
            "period": "this_month",
            "start_date": None,
            "end_date": None,
            "limit": 10,
            "response_language": "en"
        }

        result = validate_query_intent(parsed)

        assert result["query_type"] == "sum"
        assert result["category"] == "Cigarettes"
        assert result["period"] == "this_month"
        assert result["limit"] == 10
        assert result["response_language"] == "en"

    def test_invalid_query_type_defaults_to_sum(self):
        """Test that invalid query type defaults to sum."""
        parsed = {
            "intent": "query",
            "query_type": "invalid_type",
            "category": None,
            "period": "today",
            "response_language": "en"
        }

        result = validate_query_intent(parsed)

        assert result["query_type"] == "sum"

    def test_missing_limit_defaults_to_ten(self):
        """Test that missing limit defaults to 10."""
        parsed = {
            "intent": "query",
            "query_type": "list",
            "category": None,
            "period": "this_week",
            "response_language": "en"
        }

        result = validate_query_intent(parsed)

        assert result["limit"] == 10


# Note: Full integration tests with actual Groq API calls should be run separately
# These tests only validate the data validation logic
