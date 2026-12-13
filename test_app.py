"""Database tests. Each test gets its own on-disk SQLite file."""

import json
import sqlite3
from contextlib import closing
from datetime import datetime

import pytest

import database


@pytest.fixture(autouse=True)
def db_path(tmp_path, monkeypatch):
    """Redirect every database operation before the test opens a connection."""
    path = tmp_path / "test_feedback.db"
    monkeypatch.setattr(database, "DB_PATH", path)
    return path


@pytest.fixture
def submit(db_path):
    """Initialize the test table and provide a fictional submission."""
    database.create_table()
    sample = {
        "event_name": "Python workshop",
        "comments": "The instructor's examples were helpful.",
        "sentiment": "Positive",
        "urgency": "Low",
        "topics": ["Content"],
        "suggested_action": "Keep the worked examples.",
    }

    def insert(**changes):
        return database.add_feedback(**(sample | changes))

    return insert


def test_database_creation(db_path):
    assert not db_path.exists()
    database.create_table()
    assert db_path.is_file()


def test_feedback_table_creation(db_path):
    database.create_table()
    with closing(sqlite3.connect(db_path)) as connection:
        columns = connection.execute("PRAGMA table_info(feedback)").fetchall()
    assert {row[1] for row in columns} == {
        "feedback_id", "student_name", "event_name", "comments", "sentiment",
        "urgency", "topics", "suggested_action", "submitted_at", "rating",
    }
    assert [row[1] for row in columns if row[5]] == ["feedback_id"]


def test_successful_insertion_is_committed(db_path, submit):
    record_id = submit(topics=["Content", "Speaker"])
    assert isinstance(record_id, int)
    with closing(sqlite3.connect(db_path)) as connection:
        row = connection.execute(
            "SELECT comments, topics, submitted_at FROM feedback WHERE feedback_id = ?",
            (record_id,),
        ).fetchone()
    assert row is not None
    assert row[0] == "The instructor's examples were helpful."
    assert json.loads(row[1]) == ["Content", "Speaker"]
    datetime.fromisoformat(row[2])  # The database generated a readable timestamp.


def test_retrieval_returns_newest_first_and_decodes_topics(submit):
    first_id = submit()
    second_id = submit(comments="The projector failed.", topics=["Equipment"],
                       sentiment="Negative", urgency="High", rating=2)
    database.create_table()  # Reopening the application must preserve both rows.
    records = database.get_all_feedback()
    assert [row["feedback_id"] for row in records] == [second_id, first_id]
    assert records[0]["comments"] == "The projector failed."
    assert records[0]["topics"] == ["Equipment"]
    assert records[0]["rating"] == 2


def test_total_feedback_count(submit):
    submit()
    submit(rating=4)
    assert database.get_total_feedback() == 2


def test_sentiment_summary_includes_missing_categories(submit):
    submit()
    submit()
    submit(sentiment="Negative")
    assert database.get_sentiment_summary() == {"Positive": 2, "Neutral": 0, "Negative": 1}
    submit(sentiment="Neutral")
    assert database.get_sentiment_summary() == {"Positive": 2, "Neutral": 1, "Negative": 1}


def test_average_rating_uses_only_supplied_ratings(submit):
    submit()
    assert database.get_average_rating() is None
    for rating in (1, 5, 4):
        submit(rating=rating)
    assert database.get_average_rating() == pytest.approx(10 / 3)


def test_high_urgency_filter_is_independent_of_sentiment(submit):
    first_high = submit(sentiment="Neutral", urgency="High")
    submit(sentiment="Negative", urgency="Medium")
    second_high = submit(sentiment="Negative", urgency="High")
    submit(urgency="Low")
    urgent = database.get_high_urgency_feedback()
    assert [row["feedback_id"] for row in urgent] == [second_high, first_high]
    assert all(row["urgency"] == "High" for row in urgent)


@pytest.mark.parametrize(("field", "value"), [("sentiment", "Mixed"), ("urgency", "Urgent")])
def test_invalid_classification_is_rejected(submit, field, value):
    with pytest.raises(ValueError, match=field.capitalize()):
        submit(**{field: value})
    assert database.get_total_feedback() == 0


def test_empty_database(db_path):
    database.create_table()
    assert database.get_all_feedback() == []
    assert database.get_high_urgency_feedback() == []
    assert database.get_total_feedback() == 0
    assert database.get_sentiment_summary() == {"Positive": 0, "Neutral": 0, "Negative": 0}
    assert database.get_average_rating() is None


@pytest.mark.parametrize("rating", [0, 6, 2.5, "4", True])
def test_invalid_ratings_are_rejected(submit, rating):
    with pytest.raises(ValueError, match="Rating"):
        submit(rating=rating)
    assert database.get_total_feedback() == 0


@pytest.mark.parametrize(("fields", "expected_name"), [
    ({}, None),
    ({"student_name": None}, None),
    ({"student_name": "  "}, None),
    ({"student_name": "  Alex  "}, "Alex"),
])
def test_optional_student_name(submit, fields, expected_name):
    submit(**fields)
    [record] = database.get_all_feedback()
    assert record["student_name"] == expected_name
