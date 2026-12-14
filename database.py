"""Store student feedback and provide summaries for the Streamlit pages."""

import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().with_name("feedback_analyzer.db")
SENTIMENTS = ("Positive", "Neutral", "Negative")
URGENCIES = ("Low", "Medium", "High")
TOPICS = ("Content", "Speaker", "Venue", "Equipment", "Timing", "Organisation", "General")

# SQLite's default trim removes only spaces. Include Python's other whitespace
# characters so a tab, newline or nonbreaking space alone cannot pass a CHECK.
_SQL_WHITESPACE = (
    "char(9,10,11,12,13,28,29,30,31,32,133,160,5760,8192,8193,8194,"
    "8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288)"
)
_RATING_COLUMN = """rating INTEGER CHECK (
    rating IS NULL OR (typeof(rating) = 'integer' AND rating BETWEEN 1 AND 5)
)"""


@contextmanager
def _connection():
    """Commit on success, roll back on error and always close the connection."""
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            yield connection


def create_table() -> None:
    """Initialize storage and add optional ratings to an older feedback table."""
    with _connection() as connection:
        # Keep schema inspection and changes together if two sessions start at once.
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(f"""
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT,
                event_name TEXT NOT NULL CHECK (trim(event_name, {_SQL_WHITESPACE}) <> ''),
                comments TEXT NOT NULL CHECK (trim(comments, {_SQL_WHITESPACE}) <> ''),
                sentiment TEXT NOT NULL CHECK (sentiment IN ('Positive', 'Neutral', 'Negative')),
                urgency TEXT NOT NULL CHECK (urgency IN ('Low', 'Medium', 'High')),
                topics TEXT NOT NULL CHECK (
                    CASE WHEN json_valid(topics)
                        THEN json_type(topics) = 'array' AND json_array_length(topics) > 0
                        ELSE 0
                    END
                ),
                suggested_action TEXT NOT NULL CHECK (
                    trim(suggested_action, {_SQL_WHITESPACE}) <> ''
                    AND length(suggested_action) <= 200
                ),
                submitted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    CHECK (trim(submitted_at, {_SQL_WHITESPACE}) <> ''),
                {_RATING_COLUMN}
            )
        """)
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(feedback)")}
        if "rating" not in columns:
            connection.execute(f"ALTER TABLE feedback ADD COLUMN {_RATING_COLUMN}")


def _required_text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must contain text.")
    return value.strip()


def add_feedback(
    event_name: str,
    comments: str,
    sentiment: str,
    urgency: str,
    topics: list[str],
    suggested_action: str,
    student_name: str | None = None,
    rating: int | None = None,
    *,
    skip_existing: bool = False,
) -> int | None:
    """Save one submission. Return None only when a requested duplicate check finds it."""
    event_name = _required_text(event_name, "Event name")
    comments = _required_text(comments, "Comments")
    suggested_action = _required_text(suggested_action, "Suggested action")
    if len(suggested_action) > 200:
        raise ValueError("Suggested action must be at most 200 characters.")
    if student_name is not None:
        if not isinstance(student_name, str):
            raise ValueError("Student name must be text or None.")
        student_name = student_name.strip() or None

    if sentiment not in SENTIMENTS:
        raise ValueError("Sentiment must be Positive, Neutral or Negative.")
    if urgency not in URGENCIES:
        raise ValueError("Urgency must be Low, Medium or High.")
    if not isinstance(topics, list) or not topics:
        raise ValueError("Topics must be a non-empty list.")
    if any(topic not in TOPICS for topic in topics):
        raise ValueError(f"Allowed topics: {', '.join(TOPICS)}.")
    if len(set(topics)) != len(topics) or ("General" in topics and len(topics) > 1):
        raise ValueError("Use each topic once and use General only on its own.")
    # bool is a subclass of int, but True and False are not student ratings.
    if rating is not None and (type(rating) is not int or not 1 <= rating <= 5):
        raise ValueError("Rating must be an integer from 1 to 5 or None.")

    with _connection() as connection:
        if skip_existing:
            # Serialize the check and insert across simultaneous seed runs.
            connection.execute("BEGIN IMMEDIATE")
            match = connection.execute(
                """SELECT 1 FROM feedback WHERE event_name = ? AND student_name IS ?
                   AND comments = ? LIMIT 1""",
                (event_name, student_name, comments),
            ).fetchone()
            if match is not None:
                return None
        cursor = connection.execute(
            """INSERT INTO feedback
               (event_name, comments, sentiment, urgency, topics, suggested_action, student_name, rating)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (event_name, comments, sentiment, urgency, json.dumps(topics),
             suggested_action, student_name, rating),
        )
        return cursor.lastrowid


def _read_feedback(urgency: str | None = None) -> list[dict]:
    query = "SELECT * FROM feedback"
    parameters = ()
    if urgency is not None:
        query += " WHERE urgency = ?"
        parameters = (urgency,)
    query += " ORDER BY submitted_at DESC, feedback_id DESC"

    with _connection() as connection:
        records = []
        for row in connection.execute(query, parameters):
            record = dict(row)
            try:
                record["topics"] = json.loads(record["topics"])
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid stored topics JSON in feedback {row['feedback_id']}.") from error
            records.append(record)
        return records


def get_all_feedback() -> list[dict]:
    """Return all rows newest first, with topics decoded as lists."""
    return _read_feedback()


def get_total_feedback() -> int:
    """Count all saved submissions."""
    with _connection() as connection:
        return connection.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]


def get_sentiment_summary() -> dict[str, int]:
    """Return one count for each sentiment, including absent categories."""
    counts = dict.fromkeys(SENTIMENTS, 0)
    with _connection() as connection:
        for sentiment, count in connection.execute(
            "SELECT sentiment, COUNT(*) FROM feedback GROUP BY sentiment"
        ):
            counts[sentiment] = count
    return counts


def get_average_rating() -> float | None:
    """Average supplied ratings, returning None if every rating is missing."""
    with _connection() as connection:
        return connection.execute("SELECT AVG(rating) FROM feedback").fetchone()[0]


def get_high_urgency_feedback() -> list[dict]:
    """Return High-urgency rows in the same format and order as all feedback."""
    return _read_feedback("High")
