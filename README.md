# Student Feedback Sentiment Analyzer

A local Streamlit application for a college event coordinator. Submit a fictional student comment, review its sentiment, urgency, topics and suggested action, then revisit the original feedback in a searchable SQLite database. The default **Rule-based mock mode (offline simulation)** works without an API key.

## Problem and objectives

After workshops, technical events and guest lectures, faculty receive more free-text feedback than they can quickly review. A student can praise a speaker and still report an equipment failure that needs attention. The application aims to preserve the original comment, identify recurring topics, flag urgent issues independently of sentiment and suggest a practical follow-up.

## Download and install on Windows

1. Obtain the project ZIP from the evaluator’s submission package. If you have its GitHub repository link, open the repository and select **Code → Download ZIP**.
2. Extract the ZIP into a writable folder. Open the extracted folder containing both `app.py` and `requirements.txt`. From File Explorer, type `powershell` or `cmd` in the address bar and press Enter. The terminal starts in that directory.
3. Install **64-bit Python 3.14** with the Windows Python launcher (`py`). The project was tested with Python 3.14.3. The assessment specifies Python 3.10+, but some pinned dependencies require newer versions. A web browser and internet access for the initial package installation are required. SQLite support is included with Python.

### Create the environment and install dependencies

These commands work from the project root in either PowerShell or CMD. Use a fresh environment when installing from a downloaded copy.

```text
py -3.14 --version
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Load sample data and launch

```text
.\.venv\Scripts\python.exe seed_data.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the **Local URL** printed by Streamlit, usually `http://localhost:8501`. Keep the terminal open while using the app. Press **Ctrl+C** there to stop it.

On a fresh copy, the loader creates `feedback_analyzer.db`, creates the `feedback` table and analyzes 15 fictional submissions using offline rules. Its first run prints `Inserted: 15 | Skipped: 0 | Total records available: 15`. Running it again skips those same 15 samples. A database that already contains other submissions will have a different total. To start with an empty table in a fresh copy, skip the loader and launch Streamlit directly. The app creates the database on startup.

### Optional activation

All commands above call the environment’s interpreter directly and work without activation. To use the shorter `python` command in the current terminal, choose the appropriate activation command.

**PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows CMD**

```bat
.venv\Scripts\activate.bat
```

After activation, launch with `python -m streamlit run app.py`. Use `deactivate` to leave the environment. If PowerShell blocks activation scripts, use the direct interpreter commands above.

## Using the application

| Sidebar page | What to do | What to expect |
| --- | --- | --- |
| **Submit Feedback** | Select the analysis mode. Enter an event and comment. Optionally enter a fictional name and a rating from 1–5. Choose **Analyze and Save Feedback**. | Successful validation and storage produce a receipt with a feedback ID, sentiment, urgency, topics, action and expandable JSON. A blank name appears as Anonymous in records. An omitted rating stays unrated. |
| **View Records** | Filter by event, sentiment or urgency, or search the original comments. Use **Download filtered CSV** to export the matching rows. | Records appear newest first. Each row includes the original comment, analysis, optional rating and UTC timestamp. |
| **Dashboard** | Review the sentiment chart and topic counts, then inspect the High-urgency feedback table. | Cards show total responses, counts by sentiment, High-urgency count and average rating over rated responses. A single comment can contribute to several topic counts. |

For a quick demonstration, submit **“Great speaker, but all the lab computers failed.”** in mock mode. The overall sentiment is **Neutral**, the urgency is **High**, and the topics are **Speaker** and **Equipment**. The action recommends checking the equipment before reuse.

## Application screenshots

These browser captures use a temporary local database containing the 15 fictional samples.

**Figure 1.** Submit Feedback shows the required fields, optional rating and selected offline mode.

![Submit Feedback form with event, student name, comments, rating and offline mode](screenshots/submit-feedback.png)

**Figure 2.** View Records shows saved submissions, filter controls and the filtered CSV download.

![View Records page displaying the fictional event records in descending order](screenshots/view-records.png)

**Figure 3.** The sample dashboard shows 6 Positive, 4 Neutral and 5 Negative responses, one High-urgency record and an average rating of 3.4/5.

![Dashboard displaying the sample response counts, sentiment chart and topic table](screenshots/dashboard.png)

## Analysis modes and configuration

**Mock mode** uses deterministic English word and phrase rules. It recognizes common negations, collects distinct topics and classifies mixed praise and criticism as Neutral. Separate urgency rules flag problems such as serious equipment failures. It is an offline simulation with no trained model. Allowed topics are Content, Speaker, Venue, Equipment, Timing, Organisation and General.

**Instructor API mode** supports a confirmed OpenAI-compatible Chat Completions service. Confirm the base URL, model identifier and authentication requirements with the instructor. To create a local configuration file for the first time, run the command for your shell and then open `.env` in a text editor.

| Shell | Create the local configuration |
| --- | --- |
| PowerShell | `Copy-Item .env.example .env` |
| CMD | `copy .env.example .env` |

| Variable | Value to supply |
| --- | --- |
| `ANALYSIS_MODE` | `mock` by default. Use `api` for a confirmed instructor endpoint. |
| `LLM_BASE_URL` | Instructor’s base URL including any API prefix, such as `/v1`. The adapter appends `/chat/completions`. |
| `LLM_MODEL` | Model identifier supplied by the instructor. |
| `LLM_API_KEY` | Credential supplied privately by the instructor if authentication is required. |

Restart Streamlit after changing the configuration. Existing process environment variables take precedence over `.env`. The sidebar also permits an explicit mode selection. API mode sends the comment separately from the system instructions, validates the returned JSON and displays an error if analysis fails. To retry offline, select mock mode and submit again. Live instructor connectivity remains unverified. [Configuration template](.env.example) · [System prompt](SYSTEM_PROMPT.md)

## Technology and architecture

| Technology | Purpose |
| --- | --- |
| Python and its virtual environment | Run the application, isolate dependencies and load sample data. |
| Streamlit and pandas | Render the interface, chart and tables, and prepare CSV exports. |
| SQLite through Python’s `sqlite3` | Store and retrieve feedback on the local machine. |
| Requests and python-dotenv | Call the optional endpoint and load its configuration. |
| pytest and Streamlit AppTest | Test validation, analysis, persistence, duplicate prevention and dashboard calculations. |
| Git and GitHub | Support version control and assessment submission. |

**Submission flow:** `app.py` collects the form → `analyzer.py` validates inputs and analyzes the comment → the result is validated → `database.py` commits the row → the interface shows its ID. View Records and Dashboard read saved rows. Refreshing a displayed receipt does not submit the form again.

### Project structure

```text
student-feedback-analyzer/
├── app.py                Streamlit interface and three pages
├── analyzer.py           Input validation, offline rules, optional API and output checks
├── database.py           SQLite schema, inserts, retrieval and summaries
├── seed_data.py          Repeatable loader for 15 fictional comments
├── test_app.py           Automated test suite
├── requirements.txt      Pinned Python packages
├── .env.example          Configuration template with empty API settings
├── .gitignore            Exclusions for secrets, generated databases and local files
├── screenshots/          Application screenshots used in this README
├── REQUIREMENTS.md       Original assessment brief
├── SYSTEM_PROMPT.md      Model instructions and output examples
├── PROJECT_REPORT.md     Academic report and verification evidence
├── PROMPTS.md            Development prompt history
└── README.md             Installation and evaluation guide
```

Setup creates `.venv/`. The app or seeder creates `feedback_analyzer.db` beside `database.py`. An evaluator can reproduce the demonstration from source without a prebuilt database.

### Database schema

The `feedback` table stores one row per saved submission.

| Column | SQLite type | Meaning and constraints |
| --- | --- | --- |
| `feedback_id` | INTEGER | Autoincrement primary key |
| `student_name` | TEXT | Optional. A blank name is stored as NULL. |
| `event_name` | TEXT | Required, nonblank event name |
| `comments` | TEXT | Required, nonblank original comment |
| `sentiment` | TEXT | Positive, Neutral or Negative |
| `urgency` | TEXT | Low, Medium or High |
| `topics` | TEXT | Required non-empty JSON array. Python validates allowed topic labels. |
| `suggested_action` | TEXT | Required, nonblank recommendation of up to 200 characters |
| `submitted_at` | TEXT | Automatically generated UTC timestamp |
| `rating` | INTEGER | NULL or a whole number from 1 to 5 |

Inserts bind values to SQL placeholders. The application decodes stored JSON topics for display. The seeder skips matching event, student name and comment combinations in a transaction, preserving earlier submissions.

## Run the automated tests

From the project root, run:

```text
.\.venv\Scripts\python.exe -m pytest -q
```

The README verification run passed **93 tests**. Tests use temporary SQLite databases. They cover all sentiment and urgency categories, validation errors, optional fields, readback, averages, mock and simulated API paths, repeat sample loads and the seeded dashboard.

## Security and limitations

Use only fictional student data for the assessment. API mode transmits the comment to the configured service. Keep credentials in a private environment or local `.env` file. Keep keys, database copies with student records and secrets out of screenshots, CSV exports and repository submissions. The provided `.gitignore` excludes local `.env` files and SQLite databases.

The rule-based classifier has a limited English vocabulary. Sarcasm and indirect criticism can be misclassified, so coordinators should read the original comment before acting. The mode appears on the submission receipt. A future schema change could retain that mode with each saved row. A larger independently labelled dataset would allow evaluation on previously unseen feedback.

## AI-assisted development and references

ChatGPT and Codex assisted with requirements analysis, system prompt design, Python implementation, testing and documentation. The runtime uses the selected analysis mode. The following files record the assessment requirements, design decisions and prompts.

- [Original assessment requirements](REQUIREMENTS.md)
- [Academic project report and test evidence](PROJECT_REPORT.md)
- [Chronological development prompt history](PROMPTS.md)
- [Analyzer system prompt and JSON examples](SYSTEM_PROMPT.md)
