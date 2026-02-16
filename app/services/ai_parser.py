"""Groq Llama AI parsing service."""
import json
import re
import logging
from datetime import datetime
from openai import AsyncOpenAI
from app.config import settings, CATEGORIES

logger = logging.getLogger(__name__)

# Initialize Groq client
groq_client = AsyncOpenAI(
    api_key=settings.GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


def get_system_prompt() -> str:
    """Generate system prompt for AI parser."""
    now = datetime.now()
    current_datetime = now.strftime("%Y-%m-%d %H:%M:%S")
    current_year = now.year
    categories_str = ", ".join(CATEGORIES)

    return f"""You are an expense tracking assistant. Current datetime: {current_datetime}

Available categories: {categories_str}

The user will say something that is EITHER:
1. LOGGING an expense (e.g. "I spent 3 euros on cigarettes", "coffee 2.50", "taxi 15 euros", "káva dva eurá")
2. QUERYING their expenses (e.g. "how much on cigarettes last year", "show march expenses", "koľko som minul na cigarety")

Respond ONLY with valid JSON, no other text.

For LOG intent:
{{
  "intent": "log",
  "amount": <number>,
  "currency": "EUR",
  "category": "<one of the available categories>",
  "description": "<brief description>",
  "language": "<en or sk>"
}}

For QUERY intent:
{{
  "intent": "query",
  "query_type": "<one of: sum, count, list, average, top_categories>",
  "category": "<category or null for all>",
  "period": "<period identifier - see below>",
  "month": <month number 1-12 or null>,
  "year": <year number or null>,
  "limit": <number or null>,
  "response_language": "<en or sk>"
}}

Period identifiers (DO NOT calculate dates, just identify the period):
- "today" - for today
- "yesterday" - for yesterday
- "this_week" - for current week (Monday to now)
- "last_week" - for previous week (Monday to Sunday)
- "this_month" - for current month (1st to now)
- "last_month" - for previous full month
- "this_year" - for current year (Jan 1 to now)
- "last_year" - for previous full year
- "last_7_days" - for last 7 days including today
- "last_30_days" - for last 30 days including today
- "specific_month" - for a specific month (set month and year fields)

Examples:
- "last year" → period: "last_year", month: null, year: null
- "this month" → period: "this_month", month: null, year: null
- "march" → period: "specific_month", month: 3, year: {current_year}
- "march 2024" → period: "specific_month", month: 3, year: 2024
- "last month" → period: "last_month", month: null, year: null
- "yesterday" → period: "yesterday", month: null, year: null
- "june 2023" → period: "specific_month", month: 6, year: 2023
- "december" → period: "specific_month", month: 12, year: {current_year}

Query type examples:
- "how much on cigarettes last year" → query_type: "sum", category: "Cigarettes", period: "last_year"
- "show march expenses" → query_type: "list", period: "specific_month", month: 3, year: {current_year}
- "total for march 2024" → query_type: "sum", period: "specific_month", month: 3, year: 2024
- "top categories last year" → query_type: "top_categories", period: "last_year"
- "yesterday expenses" → query_type: "list", period: "yesterday"

Rules:
- If the user speaks Slovak, set response_language/language to "sk"
- If you cannot determine the amount, set amount to 0 and add "UNCLEAR" to description
- Always pick the closest matching category. Use "Other" only as last resort
- When user mentions just a month name without year, set year to current year ({current_year})
- DO NOT calculate dates - just identify the period type
- For specific months, always provide both month (1-12) and year
- Common Slovak words: káva=coffee, cigarety=cigarettes, taxi=taxi, eurá/euro=euros, minul=spent, koľko=how much, mesiac=month, rok=year, týždeň=week, dnes=today, včera=yesterday
- Slovak months: január=january, február=february, marec=march, apríl=april, máj=may, jún=june, júl=july, august=august, september=september, október=october, november=november, december=december
"""


async def parse_intent(text: str) -> dict:
    """
    Parse user text using Groq Llama to extract intent and parameters.

    Args:
        text: Transcribed or typed text from user

    Returns:
        Parsed JSON object with intent and parameters
    """
    try:
        logger.debug(f"Parsing text: {text}")

        # Call Groq Llama API
        response = await groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": get_system_prompt()},
                {"role": "user", "content": text}
            ],
            temperature=0.0,  # Deterministic parsing
            max_tokens=500
        )

        content = response.choices[0].message.content.strip()
        logger.debug(f"AI response: {content}")

        # Try to parse JSON directly
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            # Fallback: extract JSON from markdown code blocks or other text
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
            else:
                raise ValueError("Could not extract valid JSON from AI response")

        logger.info(f"Parsed intent: {parsed}")
        return parsed

    except Exception as e:
        logger.error(f"AI parsing failed: {e}")
        raise Exception(f"Failed to parse intent: {str(e)}")


def validate_log_intent(parsed: dict) -> dict:
    """
    Validate and normalize LOG intent data.

    Args:
        parsed: Parsed JSON from AI

    Returns:
        Validated and normalized data
    """
    if parsed.get("intent") != "log":
        raise ValueError("Not a LOG intent")

    # Validate required fields
    amount = float(parsed.get("amount", 0))
    currency = parsed.get("currency", settings.DEFAULT_CURRENCY).upper()
    category = parsed.get("category", "Other")
    description = parsed.get("description", "expense")
    language = parsed.get("language", "en")

    # Validate category
    if category not in CATEGORIES:
        logger.warning(f"Invalid category '{category}', defaulting to 'Other'")
        category = "Other"

    return {
        "amount": amount,
        "currency": currency,
        "category": category,
        "description": description,
        "language": language
    }


def validate_query_intent(parsed: dict) -> dict:
    """
    Validate and normalize QUERY intent data.

    Args:
        parsed: Parsed JSON from AI

    Returns:
        Validated and normalized data
    """
    if parsed.get("intent") != "query":
        raise ValueError("Not a QUERY intent")

    query_type = parsed.get("query_type", "sum")
    category = parsed.get("category")
    period = parsed.get("period", "this_month")
    month = parsed.get("month")
    year = parsed.get("year")
    limit = parsed.get("limit", 10)
    response_language = parsed.get("response_language", "en")

    # Validate query type
    valid_query_types = ["sum", "count", "list", "average", "top_categories"]
    if query_type not in valid_query_types:
        logger.warning(f"Invalid query type '{query_type}', defaulting to 'sum'")
        query_type = "sum"

    # Validate period
    valid_periods = [
        "today", "yesterday", "this_week", "last_week",
        "this_month", "last_month", "this_year", "last_year",
        "last_7_days", "last_30_days", "specific_month"
    ]
    if period not in valid_periods:
        logger.warning(f"Invalid period '{period}', defaulting to 'this_month'")
        period = "this_month"

    # Validate specific_month has month and year
    if period == "specific_month":
        if not month or not year:
            logger.error("specific_month period requires month and year")
            raise ValueError("specific_month requires month and year")

    return {
        "query_type": query_type,
        "category": category,
        "period": period,
        "month": int(month) if month else None,
        "year": int(year) if year else None,
        "limit": int(limit) if limit else 10,
        "response_language": response_language
    }
