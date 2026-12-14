
"""Analyze fictional student feedback using offline rules or a configured instructor API."""

import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

from database import SENTIMENTS, TOPICS, URGENCIES

PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / ".env", override=False)

MODE_LABELS = {"mock": "Rule-based mock mode (offline simulation)", "api": "Instructor API"}
FIELDS = {"sentiment", "urgency", "topics", "suggested_action"}
MOCK_HINT = "Select mock mode explicitly to use the offline simulation."

# Whole-word patterns keep terms like "mic" from matching unrelated words.
TOPIC_PATTERNS = {
    "Content": r"content|examples?|materials?|curriculum|exercises?|slides?|syllabus",
    "Speaker": r"speakers?|presenters?|instructors?|lecturers?|trainers?",
    "Venue": r"venue|rooms?|seating|seats?|hall|facilities|auditorium",
    "Equipment": r"equipment|computers?|projectors?|audio|microphones?|mics?|wifi|wi-fi|laptops?|wiring|fire alarms?",
    "Timing": r"timing|schedule|pace|pacing|rushed|fast|slow|late|delays?|time",
    "Organisation": r"organi[sz]ation|organi[sz]ed|registration|coordination|logistics",
}
PRAISE = r"excellent|great|helpful|useful|clear|good|engaging|enjoyed|loved|informative|amazing|fantastic|worked well|well organi[sz]ed"
CRITICISM = r"poor|bad|awful|terrible|unclear|confusing|boring|disappointing|unhelpful|uncomfortable"
FAULT = r"failed|failures?|broke down|broken|unusable|malfunctioning|did not work|not (?:working|functional|work)|stopped working"
HAZARD = r"unsafe|not safe|dangerous|safety (?:concerns?|issues?|hazards?|risks?|problems?)|exposed (?:wires?|wiring)|blocked (?:fire |emergency )?exits?|fire hazard"
PACE_PROBLEM = r"too (?:fast|slow)|rushed|fast[- ]paced|fast presentation(?: pace)?|pace was (?:very )?fast|presentation was (?:very )?fast"
OTHER_PROBLEM = r"cut(?:s)? out|intermittent|delayed|overcrowded|disorgani[sz]ed"
NEGATION = re.compile(r"\b(?:not|never|no|without)(?: (?:very|really|any|major|serious|a))* $")
INSTRUCTION = re.compile(r"^(?:please )?(?:ignore\b|return\b|output\b|classify\b|label\b|respond\b)")
FOLLOW_UP = {
    "Content": "Review the material mentioned and ask which part needs revision.",
    "Speaker": "Discuss the delivery feedback with the presenter before the next session.",
    "Venue": "Inspect the reported room conditions before the next event.",
    "Equipment": "Check the reported equipment before the next session.",
    "Timing": "Review the session timing with the presenter and adjust the schedule.",
    "Organisation": "Review the reported coordination issue with the organising team.",
    "General": "Ask which part of the event needs improvement.",
}


def _required_text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must contain text.")
    return value.strip()


def validate_inputs(event_name: str, comments: str, student_name: str | None = None,
                    rating: int | None = None) -> dict:
    """Return cleaned form fields ready for database.add_feedback."""
    if student_name is not None and not isinstance(student_name, str):
        raise ValueError("Student name must be text or None.")
    if rating is not None and (type(rating) is not int or not 1 <= rating <= 5):
        raise ValueError("Rating must be an integer from 1 to 5 or None.")
    return {
        "event_name": _required_text(event_name, "Event name"),
        "comments": _required_text(comments, "Comments"),
        "student_name": (student_name or "").strip() or None,
        "rating": rating,
    }


def _unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("Analysis contains a duplicate JSON key.")
        obj[key] = value
    return obj


def validate_analysis(result: dict | str) -> dict:
    """Parse JSON when needed and return a validated four-field dictionary."""
    if isinstance(result, str):
        result = json.loads(result, object_pairs_hook=_unique_keys)
    if not isinstance(result, dict) or set(result) != FIELDS:
        raise ValueError("Analysis must contain exactly the four required fields.")
    if result["sentiment"] not in SENTIMENTS or result["urgency"] not in URGENCIES:
        raise ValueError("Invalid sentiment or urgency.")
    topics = result["topics"]
    if not isinstance(topics, list) or not topics or any(t not in TOPICS for t in topics):
        raise ValueError("Topics must be a non-empty list of allowed topic labels.")
    if len(topics) != len(set(topics)) or ("General" in topics and len(topics) > 1):
        raise ValueError("Use unique topics and use General only on its own.")
    action = _required_text(result["suggested_action"], "Suggested action")
    if len(action) > 200:
        raise ValueError("Suggested action must be at most 200 characters.")
    return {**result, "topics": list(topics), "suggested_action": action}


def _matches(pattern, text):
    return re.finditer(r"\b(?:" + pattern + r")\b", text)


def _asserted(pattern, text):
    """Match a signal only if it is not preceded by a local negation."""
    return any(not NEGATION.search(text[max(0, m.start() - 60):m.start()]) for m in _matches(pattern, text))


def _clause_result(clause, topics):
    """Return praise, criticism, urgency and a follow-up for one clause."""
    positive = negative = False
    for pattern, is_praise in ((PRAISE, True), (CRITICISM, False)):
        for match in _matches(pattern, clause):
            negated = bool(NEGATION.search(clause[max(0, match.start() - 60):match.start()]))
            if is_praise != negated:
                positive = True
            else:
                negative = True

    topic = topics[0] if topics else "General"
    if _asserted(HAZARD, clause):
        return positive, True, "High", "Ask the coordinator to address the reported safety concern before the next session."
    if _asserted(FAULT, clause):
        if "Equipment" in topics:
            return positive, True, "High", "Arrange a check of the faulty equipment before it is used again."
        return positive, True, "Medium", FOLLOW_UP[topic]
    if _asserted(PACE_PROBLEM, clause):
        return positive, True, "Medium", "Adjust the presentation pace and check that students can follow each step."
    if negative and "Equipment" in topics:
        return positive, True, "Medium", FOLLOW_UP["Equipment"]
    if _asserted(OTHER_PROBLEM, clause):
        return positive, True, "Medium", FOLLOW_UP[topic]
    return positive, negative, "Low", FOLLOW_UP[topic]


def _feedback_clauses(text):
    """Separate opinions joined by 'and' when a new named topic follows."""
    signal = "|".join((PRAISE, CRITICISM, HAZARD, FAULT, PACE_PROBLEM, OTHER_PROBLEM))
    for sentence in re.split(r"[.!?;,\n]+|\b(?:but|however|whereas)\b", text):
        parts = re.split(r"\band\b", sentence)
        clause = parts[0]
        for part in parts[1:]:
            new_subject = any(any(_matches(pattern, part)) for pattern in TOPIC_PATTERNS.values())
            if new_subject and any(_matches(signal, clause)):
                yield clause.strip()
                clause = part
            else:
                clause += " and " + part
        yield clause.strip()


def _mock_analysis(comments):
    text = comments.casefold().replace("’", "'").replace("n't", " not")
    text = re.sub(r"[^\S\n]+", " ", text)
    all_topics = set()
    praise = criticism = False
    urgency = "Low"
    action = "Ask for one specific observation about the event."
    best_issue = None
    for clause in _feedback_clauses(text):
        if not clause or INSTRUCTION.match(clause):
            continue
        topics = [name for name, pattern in TOPIC_PATTERNS.items() if any(_matches(pattern, clause))]
        all_topics.update(topics)
        liked, disliked, level, follow_up = _clause_result(clause, topics)
        praise |= liked
        criticism |= disliked
        if disliked:
            # Highest urgency first, then the published topic order for ties.
            topic = topics[0] if topics else "General"
            priority = (URGENCIES.index(level), -TOPICS.index(topic))
            if best_issue is None or priority > best_issue:
                best_issue, urgency, action = priority, level, follow_up

    topics = [topic for topic in TOPICS if topic in all_topics] or ["General"]
    sentiment = "Neutral"
    if praise and not criticism:
        sentiment = "Positive"
        if topics == ["General"]:
            action = "Ask which part worked well so the team can repeat it."
        else:
            action = f"Retain the aspects of {topics[0].lower()} that the student praised."
    elif criticism and not praise:
        sentiment = "Negative"
    return {"sentiment": sentiment, "urgency": urgency, "topics": topics, "suggested_action": action}


def get_analysis_mode(mode: str | None = None) -> str:
    """Resolve an explicit selection or ANALYSIS_MODE, defaulting to mock."""
    selected = os.getenv("ANALYSIS_MODE", "mock") if mode is None else mode
    selected = selected.strip().lower()
    if selected not in MODE_LABELS:
        raise ValueError("Choose mock or api for the analysis mode.")
    return selected


def _api_analysis(comments):
    base = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("LLM_MODEL", "").strip()
    key = os.getenv("LLM_API_KEY", "").strip()
    if not base or not model:
        raise RuntimeError("API mode requires LLM_BASE_URL and LLM_MODEL. " + MOCK_HINT)
    address = urlsplit(base)
    if (address.scheme not in ("https", "http") or not address.hostname
            or address.query or address.fragment or address.username or address.password):
        raise ValueError("Use the instructor's confirmed Chat Completions API base URL.")
    try:
        prompt = (PROJECT_DIR / "SYSTEM_PROMPT.md").read_text(encoding="utf-8")
    except OSError:
        raise RuntimeError("Could not read SYSTEM_PROMPT.md. " + MOCK_HINT) from None

    messages = [{"role": "system", "content": prompt}, {"role": "user", "content": comments}]
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    try:
        response = requests.post(
            base + "/chat/completions", json={"model": model, "messages": messages},
            headers=headers, timeout=(5, 20), allow_redirects=False,
        )
    except requests.Timeout:
        raise RuntimeError("Instructor API request timed out. " + MOCK_HINT) from None
    except requests.RequestException:
        raise RuntimeError("Could not connect to the configured instructor API. " + MOCK_HINT) from None
    if response.status_code in (401, 403):
        raise RuntimeError("Instructor API denied access. Check LLM_API_KEY. " + MOCK_HINT)
    if response.status_code != 200:
        raise RuntimeError(f"Instructor API returned HTTP {response.status_code}. " + MOCK_HINT)
    try:
        content = response.json()["choices"][0]["message"]["content"]
        if not isinstance(content, str):
            raise ValueError("Expected a text response.")
        return validate_analysis(content)
    except (ValueError, IndexError, KeyError, TypeError, RecursionError):
        raise RuntimeError("Instructor API returned an invalid analysis response. " + MOCK_HINT) from None


def analyze_feedback(comments: str, *, mode: str | None = None) -> dict:
    """Analyze one comment. API failures are reported without changing mode."""
    comments = _required_text(comments, "Comments")
    if get_analysis_mode(mode) == "api":
        return _api_analysis(comments)
    return validate_analysis(_mock_analysis(comments))
