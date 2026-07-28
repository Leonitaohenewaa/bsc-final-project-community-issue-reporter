CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL CHECK (length(title) BETWEEN 3 AND 100),
    description TEXT NOT NULL CHECK (length(description) BETWEEN 10 AND 1000),
    category TEXT NOT NULL CHECK (category IN ('roads', 'sanitation', 'water', 'electricity', 'safety', 'other')),
    location TEXT NOT NULL CHECK (length(location) BETWEEN 3 AND 150),
    status TEXT NOT NULL DEFAULT 'reported' CHECK (status IN ('reported', 'in_progress', 'resolved')),
    priority TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

