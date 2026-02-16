"""Database schema and table creation."""

CREATE_EXPENSES_TABLE = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL,
    currency TEXT NOT NULL DEFAULT 'EUR',
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT (datetime('now')),
    language TEXT DEFAULT 'en',
    raw_transcript TEXT,

    -- Generated columns for easy date filtering
    created_date TEXT GENERATED ALWAYS AS (date(created_at)) STORED,
    year INTEGER GENERATED ALWAYS AS (CAST(strftime('%Y', created_at) AS INTEGER)) STORED,
    month INTEGER GENERATED ALWAYS AS (CAST(strftime('%m', created_at) AS INTEGER)) STORED,
    week INTEGER GENERATED ALWAYS AS (CAST(strftime('%W', created_at) AS INTEGER)) STORED,
    day_of_week INTEGER GENERATED ALWAYS AS (CAST(strftime('%w', created_at) AS INTEGER)) STORED
);
"""

CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_created_at ON expenses(created_at);",
    "CREATE INDEX IF NOT EXISTS idx_created_date ON expenses(created_date);",
    "CREATE INDEX IF NOT EXISTS idx_category ON expenses(category);",
    "CREATE INDEX IF NOT EXISTS idx_category_date ON expenses(category, created_at);",
    "CREATE INDEX IF NOT EXISTS idx_year_month ON expenses(year, month);",
    "CREATE INDEX IF NOT EXISTS idx_year ON expenses(year);",
    "CREATE INDEX IF NOT EXISTS idx_category_year_month ON expenses(category, year, month);",
]
