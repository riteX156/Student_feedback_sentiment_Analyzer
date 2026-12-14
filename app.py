"""Streamlit interface for the Student Feedback Sentiment Analyzer."""

import sqlite3
from collections import Counter

import pandas as pd
import streamlit as st

import analyzer
import database


PAGES = ("Submit Feedback", "View Records", "Dashboard")
SENTIMENT_COLORS = {"Positive": "green", "Neutral": "gray", "Negative": "red"}
URGENCY_COLORS = {"Low": "gray", "Medium": "orange", "High": "red"}
COLUMNS = {
    "feedback_id": "Feedback ID", "event_name": "Event", "student_name": "Student",
    "comments": "Original comments", "sentiment": "Sentiment", "urgency": "Urgency",
    "topics": "Topics", "suggested_action": "Suggested action", "rating": "Rating",
    "submitted_at": "Submitted (UTC)",
}


def show_result(saved):
    """Keep the last receipt visible across reruns, including its original mode."""
    record_id, mode, result = saved
    st.success(f"Saved feedback #{record_id}.")
    with st.container(border=True):
        st.subheader("Analysis result")
        st.caption(analyzer.MODE_LABELS[mode])
        with st.container(horizontal=True):
            st.badge(result["sentiment"], color=SENTIMENT_COLORS[result["sentiment"]])
            st.badge(f'{result["urgency"]} urgency', color=URGENCY_COLORS[result["urgency"]])
        st.markdown("**Extracted topics**")
        st.text(" · ".join(result["topics"]))
        st.markdown("**Suggested action**")
        st.text(result["suggested_action"])
        with st.expander("Structured JSON"):
            st.json(result)


def submit_feedback(mode):
    st.header("Submit Feedback")
    st.caption("Use fictional student feedback for this assessment.")
    with st.form("feedback"):
        event_col, name_col = st.columns(2)
        event = event_col.text_input("Event name (required)", key="event")
        name = name_col.text_input("Student name (optional)", key="student")
        comment = st.text_area("Feedback comments (required)", key="comments", height=135)
        rating = st.selectbox("Rating (optional)", [None, 1, 2, 3, 4, 5],
                              format_func=lambda n: "Not Rated" if n is None else str(n),
                              key="rating")
        submitted = st.form_submit_button("Analyze and Save Feedback", type="primary",
                                          icon=":material/check:", key="save", disabled=mode is None)

    # Only the form submission event can reach the insert. A receipt is display-only.
    if submitted:
        st.session_state.pop("receipt", None)
        try:
            form = analyzer.validate_inputs(event, comment, student_name=name, rating=rating)
        except ValueError as error:
            st.error(str(error))
            return
        try:
            with st.spinner("Analyzing feedback…"):
                analysis = analyzer.validate_analysis(analyzer.analyze_feedback(form["comments"], mode=mode))
        except (RuntimeError, ValueError):
            if mode == "api":
                st.error("Instructor API analysis failed. Check the endpoint, model and credentials, "
                         "or explicitly select the offline simulation and submit again.")
            else:
                st.error("The offline analyzer could not produce a valid result. Please review the comment.")
            return
        try:
            record_id = database.add_feedback(**form, **analysis)
        except (sqlite3.Error, ValueError):
            st.error("Feedback could not be saved. Check that the database is writable and try again.")
            return
        st.session_state.receipt = (record_id, mode, analysis)
    if "receipt" in st.session_state:
        show_result(st.session_state.receipt)


def records_frame(rows):
    """Format stored fields once for both the records table and CSV export."""
    frame = pd.DataFrame(rows, columns=list(COLUMNS))
    frame["student_name"] = frame["student_name"].fillna("Anonymous")
    frame["topics"] = frame["topics"].map(", ".join)
    frame["rating"] = frame["rating"].astype("Int64")
    return frame.rename(columns=COLUMNS)


def csv_download(frame):
    """Quote formula-like student text for spreadsheet readers."""
    export = frame.copy()
    for column in ("Student", "Event", "Original comments", "Suggested action"):
        export[column] = export[column].map(
            lambda text: "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text
        )
    return export.to_csv(index=False, na_rep="Not Rated").encode("utf-8-sig")


def view_records():
    st.header("View Records")
    rows = database.get_all_feedback()
    if not rows:
        st.info("No feedback has been saved yet.")
        return
    events = sorted({row["event_name"] for row in rows}, key=str.casefold)
    with st.container(border=True):
        cols = st.columns(3)
        event = cols[0].selectbox("Event", events, index=None, placeholder="All events", key="filter_event")
        sentiment = cols[1].selectbox("Sentiment", database.SENTIMENTS, index=None,
                                      placeholder="All sentiments", key="filter_sentiment")
        urgency = cols[2].selectbox("Urgency", database.URGENCIES, index=None,
                                    placeholder="All urgency levels", key="filter_urgency")
        search = st.text_input("Search comments", icon=":material/search:", key="search").strip().casefold()
    matches = [row for row in rows
               if (event is None or row["event_name"] == event)
               and (sentiment is None or row["sentiment"] == sentiment)
               and (urgency is None or row["urgency"] == urgency)
               and search in row["comments"].casefold()]
    if not matches:
        st.info("No records match these filters. Clear a filter or change the search.")
        return
    frame = records_frame(matches)
    st.caption(f"Showing {len(matches)} of {len(rows)} responses · Newest first")
    st.dataframe(frame, hide_index=True, placeholder="Not Rated",
                 alt="Saved feedback matching the filters, ordered newest first.")
    st.download_button("Download filtered CSV", csv_download(frame), file_name="filtered_feedback.csv",
                       mime="text/csv", icon=":material/download:", on_click="ignore")


def dashboard():
    st.header("Dashboard")
    # All cards and charts use the same read, so their totals agree.
    rows = database.get_all_feedback()
    counts = Counter(row["sentiment"] for row in rows)
    urgent = [row for row in rows if row["urgency"] == "High"]
    ratings = [row["rating"] for row in rows if row["rating"] is not None]
    average = f"{sum(ratings) / len(ratings):.1f} / 5" if ratings else "No ratings yet"
    for group in (
        [("Total responses", len(rows)), ("High urgency", len(urgent)), ("Average rating", average)],
        [(label, counts[label]) for label in database.SENTIMENTS],
    ):
        for column, (label, value) in zip(st.columns(3), group):
            column.metric(label, value, border=True)
    if not rows:
        st.info("Submit feedback to see sentiment trends and topics.")
        return

    left, right = st.columns(2)
    with left.container(border=True):
        st.subheader("Sentiment distribution")
        distribution = pd.DataFrame({"Sentiment": database.SENTIMENTS,
                                     "Responses": [counts[label] for label in database.SENTIMENTS],
                                     "Color": ["#278252", "#767676", "#bd4448"]})
        st.bar_chart(distribution, x="Sentiment", y="Responses", color="Color", sort=False,
                     alt="Response counts by sentiment, also shown in the metric cards.")
    with right.container(border=True):
        st.subheader("Topics mentioned")
        topics = Counter(topic for row in rows for topic in row["topics"])
        st.dataframe(pd.DataFrame(topics.most_common(), columns=["Topic", "Responses"]),
                     hide_index=True, alt="Number of responses mentioning each topic, most frequent first.")
    st.subheader("High-urgency feedback")
    if urgent:
        st.dataframe(records_frame(urgent)[["Event", "Original comments", "Suggested action"]],
                     hide_index=True, alt="High-urgency feedback with the event and recommended follow-up.")
    else:
        st.info("No high-urgency feedback.")
    with st.expander("All feedback"):
        st.dataframe(records_frame(rows), hide_index=True, placeholder="Not Rated",
                     alt="All saved feedback, newest first.")


def main():
    st.set_page_config(page_title="Student Feedback Sentiment Analyzer", page_icon=":material/forum:",
                       layout="wide")
    st.title("Student Feedback Sentiment Analyzer")
    with st.sidebar:
        page = st.radio("Navigation", PAGES, key="page")
        st.divider()
        modes = list(analyzer.MODE_LABELS)
        try:
            default = modes.index(analyzer.get_analysis_mode())
        except ValueError:
            default = None
            st.warning("Choose a valid analysis mode before submitting feedback.")
        mode = st.selectbox("Analysis mode", modes, index=default, format_func=analyzer.MODE_LABELS.get,
                            placeholder="Choose a mode", key="mode")
    if mode:
        st.badge(analyzer.MODE_LABELS[mode], icon=":material/settings:", color="blue")
    try:
        database.create_table()
        if page == "Submit Feedback":
            submit_feedback(mode)
        elif page == "View Records":
            view_records()
        else:
            dashboard()
    except (sqlite3.Error, ValueError):
        st.error("Could not load the feedback database. Check access to the database file and retry.")


if __name__ == "__main__":
    main()
