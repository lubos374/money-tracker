"""Predefined SQL query templates - safe parameter extraction approach."""
from typing import Optional


def build_conditions(category: Optional[str], start_date: str, end_date: str) -> tuple[str, list]:
    """
    Build WHERE conditions and parameters for queries.
    Returns (condition_string, params_list).
    """
    conditions = []
    params = []

    # Date range condition
    conditions.append("created_date >= ? AND created_date <= ?")
    params.extend([start_date, end_date])

    # Category condition
    if category and category.lower() != "all":
        conditions.append("category = ?")
        params.append(category)

    condition_str = " AND ".join(conditions)
    return (condition_str, params)


class QueryTemplates:
    """Predefined SQL query templates with safe parameter substitution."""

    @staticmethod
    def sum_query(category: Optional[str], start_date: str, end_date: str) -> tuple[str, list]:
        """Get total sum of expenses."""
        conditions, params = build_conditions(category, start_date, end_date)
        query = f"SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE {conditions}"
        return (query, params)

    @staticmethod
    def count_query(category: Optional[str], start_date: str, end_date: str) -> tuple[str, list]:
        """Get count of expenses."""
        conditions, params = build_conditions(category, start_date, end_date)
        query = f"SELECT COUNT(*) as count FROM expenses WHERE {conditions}"
        return (query, params)

    @staticmethod
    def average_query(category: Optional[str], start_date: str, end_date: str) -> tuple[str, list]:
        """Get average expense amount."""
        conditions, params = build_conditions(category, start_date, end_date)
        query = f"SELECT COALESCE(AVG(amount), 0) as average FROM expenses WHERE {conditions}"
        return (query, params)

    @staticmethod
    def list_query(category: Optional[str], start_date: str, end_date: str, limit: int = 10) -> tuple[str, list]:
        """Get list of expenses."""
        conditions, params = build_conditions(category, start_date, end_date)
        query = f"SELECT * FROM expenses WHERE {conditions} ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        return (query, params)

    @staticmethod
    def top_categories_query(start_date: str, end_date: str, limit: int = 5) -> tuple[str, list]:
        """Get top spending categories."""
        query = """
            SELECT category, SUM(amount) as total, COUNT(*) as count
            FROM expenses
            WHERE created_date >= ? AND created_date <= ?
            GROUP BY category
            ORDER BY total DESC
            LIMIT ?
        """
        params = [start_date, end_date, limit]
        return (query, params)

    @staticmethod
    def insert_expense(amount: float, currency: str, category: str, description: str,
                      language: str, raw_transcript: str) -> tuple[str, list]:
        """Insert new expense."""
        query = """
            INSERT INTO expenses (amount, currency, category, description, language, raw_transcript)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = [amount, currency, category, description, language, raw_transcript]
        return (query, params)

    @staticmethod
    def delete_last_expense() -> tuple[str, list]:
        """Delete the most recent expense."""
        query = "DELETE FROM expenses WHERE id = (SELECT id FROM expenses ORDER BY created_at DESC LIMIT 1)"
        return (query, [])

    @staticmethod
    def get_all_expenses() -> tuple[str, list]:
        """Get all expenses for CSV export."""
        query = "SELECT * FROM expenses ORDER BY created_at DESC"
        return (query, [])

    @staticmethod
    def sum_by_year(year: int, category: Optional[str] = None) -> tuple[str, list]:
        """Get sum for specific year."""
        if category:
            query = "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE year = ? AND category = ?"
            return (query, [year, category])
        else:
            query = "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE year = ?"
            return (query, [year])

    @staticmethod
    def sum_by_month(year: int, month: int, category: Optional[str] = None) -> tuple[str, list]:
        """Get sum for specific month in a year."""
        if category:
            query = "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE year = ? AND month = ? AND category = ?"
            return (query, [year, month, category])
        else:
            query = "SELECT COALESCE(SUM(amount), 0) as total FROM expenses WHERE year = ? AND month = ?"
            return (query, [year, month])

    @staticmethod
    def compare_months(year1: int, month1: int, year2: int, month2: int, category: Optional[str] = None) -> tuple[str, list]:
        """Compare two months side by side."""
        if category:
            query = """
                SELECT
                    COALESCE(SUM(CASE WHEN year = ? AND month = ? THEN amount ELSE 0 END), 0) as period1_total,
                    COALESCE(SUM(CASE WHEN year = ? AND month = ? THEN amount ELSE 0 END), 0) as period2_total,
                    COALESCE(COUNT(CASE WHEN year = ? AND month = ? THEN 1 END), 0) as period1_count,
                    COALESCE(COUNT(CASE WHEN year = ? AND month = ? THEN 1 END), 0) as period2_count
                FROM expenses
                WHERE category = ?
            """
            return (query, [year1, month1, year2, month2, year1, month1, year2, month2, category])
        else:
            query = """
                SELECT
                    COALESCE(SUM(CASE WHEN year = ? AND month = ? THEN amount ELSE 0 END), 0) as period1_total,
                    COALESCE(SUM(CASE WHEN year = ? AND month = ? THEN amount ELSE 0 END), 0) as period2_total,
                    COALESCE(COUNT(CASE WHEN year = ? AND month = ? THEN 1 END), 0) as period1_count,
                    COALESCE(COUNT(CASE WHEN year = ? AND month = ? THEN 1 END), 0) as period2_count
                FROM expenses
            """
            return (query, [year1, month1, year2, month2, year1, month1, year2, month2])

    @staticmethod
    def get_all_months_for_year(year: int, category: Optional[str] = None) -> tuple[str, list]:
        """Get breakdown by month for a specific year."""
        if category:
            query = """
                SELECT month, SUM(amount) as total, COUNT(*) as count
                FROM expenses
                WHERE year = ? AND category = ?
                GROUP BY month
                ORDER BY month
            """
            return (query, [year, category])
        else:
            query = """
                SELECT month, SUM(amount) as total, COUNT(*) as count
                FROM expenses
                WHERE year = ?
                GROUP BY month
                ORDER BY month
            """
            return (query, [year])
