# Student Feedback Sentiment Analyzer

## 1. Cover page

**AI-Assisted Software Engineering Assessment**  
Final academic project report · Assessment duration: 150 minutes

| Student detail | To be completed by the student |
| --- | --- |
| Student name | [Student name] |
| University Seat Number (USN) | [USN] |
| Branch | [Branch] |
| Semester | [Semester] |

**Technology stack** — Python, Streamlit, SQLite, pandas, pytest, Git and GitHub. An optional instructor API provides a second analysis mode.

## 2. Abstract

Faculty receive free-text feedback after college events. A comment may praise a speaker and also report a problem that needs attention. This project stores the original comment and extracts four fields that a coordinator can review: sentiment, urgency, topics and a suggested action. A Streamlit interface supports submission, record review and a summary dashboard. An offline rule-based simulation makes the workflow reproducible without a model endpoint. All 93 automated tests passed in the final report run. In a separate check of 15 fictional comments, all expected sentiment, urgency and topic combinations matched. These results establish behavior on the assessment examples. General classification accuracy has not been measured.

## 3. Problem statement

The college collects feedback after workshops, technical events and guest lectures. Faculty receive many comments and find it difficult to identify common concerns quickly. The assessment calls for a small application that stores feedback, classifies sentiment, extracts topics and highlights comments that may need attention. The event coordinator also needs a short, practical follow-up for each comment. [Assessment brief](REQUIREMENTS.md)

## 4. Project objectives

- Capture an event and a comment, with an optional student name and rating.
- Generate a consistent analysis that keeps the student's overall opinion separate from the urgency of a reported issue.
- Preserve the original feedback in SQLite so faculty can check the evidence behind a label.
- Summarise responses and recurring topics, display urgent items, and make the demonstration repeatable with fictional data and automated tests.

## 5. Features implemented

| Page | Implemented behavior |
| --- | --- |
| **Submit Feedback** | Accepts an optional name, required event and comment, and an optional integer rating of 1–5. A form submission validates the inputs, analyzes the comment, validates the result and saves one row. The receipt shows the generated ID, mode, sentiment, urgency, topics and action. An expander displays the JSON. |
| **View Records** | Shows saved rows newest first, displays missing names as Anonymous, and supports event, sentiment and urgency filters plus case-insensitive comment search. The CSV download contains the matching rows. |
| **Dashboard** | Shows total responses, three sentiment counts, High-urgency count and average rating over supplied ratings. A bar chart shows sentiment distribution. A topic table counts mentions, and an urgent-feedback table pairs comments with actions. The empty dashboard displays zero counts and “No ratings yet.” |

The sidebar identifies **Rule-based mock mode (offline simulation)** or **Instructor API**. An API error returns control to the user, who can explicitly select mock mode and resubmit. A Streamlit rerun can redisplay a receipt without inserting a second row.

## 6. Technology stack

| Technology | Role in this project |
| --- | --- |
| Python and a virtual environment | Implement form validation, classification, persistence and sample generation. The assessment specifies Python 3.10+. The final tests used Python 3.14.3. |
| Streamlit and pandas | Streamlit renders the three pages and chart. Pandas prepares tabular views and filtered CSV output. |
| SQLite and Python’s `sqlite3` | Persist submissions locally and support transactional writes, constraints and retrieval. The verification environment used SQLite 3.50.4. |
| Requests and python-dotenv | Send requests to a configured instructor endpoint and load local settings from environment variables or a project `.env` file. |
| pytest and Streamlit AppTest | Exercise validation, analysis, storage, seeding and dashboard behavior using isolated test databases. |
| Git and GitHub | Git tracks project revisions. GitHub is the assessment’s repository handoff platform. |

Dependency versions and placeholder configuration are provided in the project. [Dependency list](requirements.txt) · [Environment example](.env.example)

## 7. Application architecture and workflow

**Figure 1.** One validated write connects the submission page to the persistent records used by both review pages.

```mermaid
flowchart TD
    F["Submit Feedback · app.py"] --> I["Validate form · analyzer.py"]
    I --> M{"Selected mode"}
    M -->|Mock| R["Offline phrase rules"]
    M -->|API| A["Instructor endpoint + SYSTEM_PROMPT.md"]
    R --> V["Validate four analysis fields"]
    A --> V
    V --> W["Insert and commit · database.py"]
    W --> S[("SQLite · feedback table")]
    W --> ID["Show saved ID and result"]
    S --> H["View Records and filtered CSV"]
    S --> D["Dashboard and urgent items"]
```

The presentation layer collects input and displays the outcome. The processing layer receives only the comment for classification. The database layer binds the validated form and result values to an insert statement and returns the ID. If validation or analysis fails, the page shows an error before the insert. The dashboard reads one set of saved rows for all its calculations. [Presentation layer](app.py) · [Processing layer](analyzer.py) · [Database layer](database.py)

## 8. Database design

The project stores the `feedback` table in `feedback_analyzer.db` beside `database.py`. Tests override the module-level database path.

| Column | SQLite type | Meaning and constraints |
| --- | --- | --- |
| `feedback_id` | INTEGER | PRIMARY KEY AUTOINCREMENT. SQLite generates the identifier. |
| `student_name` | TEXT | Nullable. Blank names become NULL. |
| `event_name` | TEXT | Required, with a nonblank check. |
| `comments` | TEXT | Required original feedback, trimmed at the edges and checked for nonblank text. |
| `sentiment` | TEXT | Required. CHECK admits Positive, Neutral or Negative. |
| `urgency` | TEXT | Required. CHECK admits Low, Medium or High. |
| `topics` | TEXT | Required JSON text. SQLite checks for a valid non-empty array. Python validates its labels and uniqueness. |
| `suggested_action` | TEXT | Required, nonblank, at most 200 characters. |
| `submitted_at` | TEXT | Required, nonblank. Defaults to SQLite’s CURRENT_TIMESTAMP in UTC. |
| `rating` | INTEGER | Nullable. A supplied value must be stored as an integer from 1 through 5. |

`create_table()` initializes storage and can add the nullable rating to an earlier nine-column table. `add_feedback()` uses SQL placeholders and supplies values separately, so text containing an apostrophe remains data. The connection commits on success, rolls back on failure and closes after each operation. On retrieval, JSON topic text becomes a Python list. Records sort by timestamp and then ID, both descending. For sample loading only, a transaction checks event, optional name and comment before inserting. Repeating or concurrently running the loader preserves existing rows.

## 9. Sentiment analysis methodology

The default analyzer is a **deterministic rule-based simulation**. It uses hand-written English rules. No trained machine learning model participates in mock mode.

1. **Prepare the text.** Lowercase a working copy, normalize common contractions and whitespace, and split at punctuation and contrast words. When “and” introduces a new topic after an opinion, evaluate the parts separately. Skip clauses beginning with recognized instruction-like commands.
2. **Detect opinion.** Look for whole words and phrases expressing praise or criticism. A local negation can reverse a cue: “not helpful” is negative and “not bad” is positive. Praise alone yields Positive, criticism alone yields Negative, and both or neither yield Neutral.
3. **Extract topics.** Collect distinct matches in the defined topic order. Use General alone when no specific topic matches.
4. **Assess urgency and select an action.** A recognized safety concern or equipment failure earns High. A concrete difficulty such as rushed pacing earns Medium. Routine observations and mild criticism can remain Low. The highest-priority issue supplies the action. Praise can yield an action to retain a strength. Unclear feedback prompts a request for one specific observation.

**Validation.** Event and comment must be nonblank strings. Short meaningful comments are accepted. The optional rating must be a whole number from 1 to 5, and a blank name becomes NULL. The runtime accepts a dictionary or parses a JSON object, rejecting malformed JSON and repeated keys. It checks the following contract in Python and trims the action before checking its length.

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": [
    "sentiment",
    "urgency",
    "topics",
    "suggested_action"
  ],
  "properties": {
    "sentiment": {
      "enum": [
        "Positive",
        "Neutral",
        "Negative"
      ]
    },
    "urgency": {
      "enum": [
        "Low",
        "Medium",
        "High"
      ]
    },
    "topics": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "enum": [
          "Content",
          "Speaker",
          "Venue",
          "Equipment",
          "Timing",
          "Organisation",
          "General"
        ]
      },
      "if": {
        "contains": {
          "const": "General"
        }
      },
      "then": {
        "maxItems": 1
      }
    },
    "suggested_action": {
      "type": "string",
      "minLength": 1,
      "maxLength": 200,
      "pattern": "\\S"
    }
  }
}
```

**Observed example.** The Electronics Lab sample reports poor equipment and three failed computers. Its mock analysis was:

```json
{
  "sentiment": "Negative",
  "urgency": "High",
  "topics": [
    "Equipment"
  ],
  "suggested_action": "Arrange a check of the faulty equipment before it is used again."
}
```

**Optional API.** `ANALYSIS_MODE` defaults to `mock`. For a confirmed OpenAI-compatible Chat Completions endpoint, `api` uses `LLM_BASE_URL`, `LLM_MODEL` and, when required, `LLM_API_KEY`. The adapter sends the project system prompt and the student comment in separate message roles and validates the returned content. [System prompt](SYSTEM_PROMPT.md)

## 10. AI-assisted development process

| Order | Prompt and outcome |
| --- | --- |
| 1 | Requirement analysis established the problem, user stories, acceptance checks and assessment scope. |
| 2 | Architecture and system prompt design defined the three layers, optional rating, mixed-feedback policy and four-field output contract. |
| 3 | Database implementation added SQLite constraints and dashboard queries. A separate database-testing prompt then established isolated persistence tests. |
| 4 | Analyzer development implemented offline rules and the optional API adapter. A manual mixed-topic check exposed an action aimed at a praised venue instead of criticised organisation. The clause rule was revised and a regression test was added. |
| 5 | Application development connected submission, validation, storage and reporting in Streamlit. |
| 6 | Sample generation and final testing added 15 reproducible cases, duplicate prevention and a seeded dashboard test. |
| 7 | Final reporting reconciled the earlier design notes with the implementation and reran the complete suite. |

The complete development prompts are recorded chronologically. [Prompt history](PROMPTS.md)

## 11. Application screenshots

The project’s `screenshots/` directory contained **zero image files** at report preparation. The assessment still requires visual evidence of the running application, a saved or reloaded record, structured output with topics and urgency, the sentiment dashboard, and a validation error or an ambiguous response. Figure 1 documents the architecture. Automated results below provide behavioral evidence.

## 12. Testing performed

**Final run.** The project virtual environment executed `python -B -m pytest -q -p no:cacheprovider`. Result: **93 passed in 14.85 seconds**. The suite covers SQLite constraints and persistence, input and output validation, all sentiment and urgency categories, anonymous and unrated feedback, simulated API errors, duplicate prevention and dashboard calculations. Database tests redirect storage to temporary files. [Automated tests](test_app.py)

**Fifteen feedback cases.** A separate read-only script submitted each full seed comment to `analyze_feedback` in explicit mock mode and compared sentiment, urgency and the ordered topic list with expected values. The long comment is excerpted in the table. [Full inputs](seed_data.py)

| Case | Fictional event and input | Expected sentiment / urgency / topics | Actual sentiment / urgency / topics | Status |
| --- | --- | --- | --- | --- |
| 1 | Python Workshop — The workshop content was excellent. I used the examples to write my first loop. | Positive / Low / Content | Positive / Low / Content | Pass |
| 2 | Robotics Talk — The speaker was helpful when I asked how the wheels stayed in sync. | Positive / Low / Speaker | Positive / Low / Speaker | Pass |
| 3 | Campus Design Forum — I enjoyed the comfortable seating in the venue during the panel. | Positive / Low / Venue | Positive / Low / Venue | Pass |
| 4 | Student Research Fair — The event was well organised. Registration took less than a minute. | Positive / Low / Organisation | Positive / Low / Organisation | Pass |
| 5 | Poetry Evening — Excellent! | Positive / Low / General | Positive / Low / General | Pass |
| 6 | Film Discussion — It was OK. | Neutral / Low / General | Neutral / Low / General | Pass |
| 7 | Astronomy Meetup — We met in the hall on Tuesday and counted six telescopes. | Neutral / Low / Venue | Neutral / Low / Venue | Pass |
| 8 | Design Critique — I am still deciding what to make of it. | Neutral / Low / General | Neutral / Low / General | Pass |
| 9 | Electronics Lab — The lab equipment was poor. Three computers failed before we could finish. | Negative / High / Equipment | Negative / High / Equipment | Pass |
| 10 | Data Visualisation Talk — The presentation pace was too fast for me to copy the chart settings. | Negative / Medium / Timing | Negative / Medium / Timing | Pass |
| 11 | Debate Final — The venue was overcrowded. Our group had to stand for the final round. | Negative / Medium / Venue | Negative / Medium / Venue | Pass |
| 12 | Careers Panel — The start was delayed and the schedule left ten minutes for questions. | Negative / Medium / Timing | Negative / Medium / Timing | Pass |
| 13 | Coding Clinic — The examples were excellent, but the presenter rushed the last exercise. | Neutral / Medium / Content, Speaker, Timing | Neutral / Medium / Content, Speaker, Timing | Pass |
| 14 | Library Induction — The handout was not helpful when I tried to find the course materials. | Negative / Low / Content | Negative / Low / Content | Pass |
| 15 | Mapping Workshop — Our group spent the morning mapping the route between the library and the sports hall. […] | Positive / Low / Content, Speaker, Venue | Positive / Low / Content, Speaker, Venue | Pass |

**Aggregate check.** The isolated 15-record sample produced 6 Positive, 4 Neutral and 5 Negative results. Urgency counts were 10 Low, 4 Medium and 1 High. Twelve supplied ratings totalled 41, giving a dashboard average of 3.4/5. Three submissions were anonymous and three were unrated. A read-only query of the project database found 23 rows, including 8 earlier submissions. Its sentiment counts were 9 Positive, 6 Neutral and 8 Negative.

**Earlier checks.** The development record documents a human-selected mixed-topic example exercised from the command line, plus automated Streamlit form and navigation checks. A localhost server check downloaded a filtered CSV and verified its one matching row. Earlier database smoke checks exercised an older schema and direct constraint failures. Those observations are retained in the development notes below.

**Outstanding verification.** Browser appearance at assessment screen size, keyboard-only navigation, screenshot capture and live instructor endpoint connectivity remain unverified. The suite simulates API responses and errors. Fifteen authored examples do not establish accuracy on unseen student feedback.

## 13. Security and error handling

The assessment uses fictional submissions. Only the comment enters the API request. The system message instructs the model to treat comment text as untrusted input. The application checks every returned field before saving and presents comments in Streamlit table cells. The CSV exporter prefixes formula-like user text with an apostrophe. Parameterized SQL binds all submitted values. Credentials come from environment settings. The adapter sets connection and read timeouts, disables redirects and handles denied access, connection failures and unusable responses. The interface offers an explicit mock-mode retry and keeps service details out of displayed errors.

## 14. Limitations and future improvements

The mock vocabulary is English-specific. Sarcasm, indirect references and negation beyond a short clause can change the intended meaning. Faculty can inspect the original comment before acting. A useful evaluation would have reviewers independently label a larger fictional dataset and compare agreement by sentiment and urgency. A second improvement would persist the producing mode with each row: the current receipt shows the mode, while the database schema has no mode field. A live endpoint trial could assess JSON compliance and response quality under the instructor’s actual configuration.

## 15. Learning outcomes

The project demonstrates how to translate a business requirement into testable rules. The mixed equipment example shows why sentiment and urgency need separate fields. The SQLite work illustrates how nullable ratings affect averages and how transactions protect repeatable data loads. Comparing a generated recommendation with the original comment exposed an error that schema validation alone could not detect. These examples provide concrete material for explaining requirements, implementation decisions and verification during the viva.

## 16. Conclusion

The application supports a complete local assessment workflow from a student comment to a saved, reviewable recommendation. The 15-case demonstration exercises all seven topic labels and all urgency levels. Faculty can locate the single High-urgency sample directly and read the equipment complaint behind it. The offline workflow and database behavior are covered by repeatable tests. Screenshot evidence and live API evaluation are outstanding.

---

<details>
<summary>Appendix. Original development notes, acceptance criteria, implementation plan and phase-by-phase test evidence</summary>

The notes below preserve the decisions and observations made during development. Earlier proposals document the design at that stage. Sections 1–16 above describe the final implementation.

# Student Feedback Sentiment Analyzer — Requirement Analysis

**Assessment stage:** Requirement analysis, step 1 of 7. The primary source is the instructor’s `REQUIREMENTS.md` in the assessment repository. That folder contains a Git repository, a virtual environment and a project scaffold. The application, analyzer, database, seed-data and test Python files were empty at inspection. The features and checks below are planned work.

## 1. Problem statement and objectives

The college collects comments after workshops, technical events and guest lectures. Faculty need to see recurring concerns, such as unreliable lab equipment, and identify comments that warrant a coordinator’s attention. Reading every comment individually makes both tasks slow.

The application should retain each original comment with its event, classify sentiment, identify topics, assign urgency and suggest one practical follow-up. Faculty should be able to review individual records alongside overall sentiment counts. The evaluator should be able to demonstrate the same workflow with fictional data when the instructor’s API is unavailable.

## 2. Functional requirements and acceptance criteria

| ID | Feature | Acceptance criteria |
| --- | --- | --- |
| F1 | Submit feedback | Streamlit accepts an optional student name, a required event name and a required free-text comment. Submitting a valid event and comment with the name blank succeeds. A missing event or comment produces a field-specific message before processing. |
| F2 | Classify sentiment | Each accepted analysis has one sentiment value from `Positive`, `Neutral` or `Negative`. The displayed result follows the JSON contract in section 5. Both processing modes use the same contract. |
| F3 | Extract topics and urgency | A comment about failed lab computers identifies `equipment`. A comment about a fast presentation identifies `timing`. A comment can have several topics. Every analysis assigns exactly one urgency from `Low`, `Medium` or `High`, visible beside the topics. |
| F4 | Display the feedback dashboard | Show all stored feedback, including original comments, topics, urgency and suggested actions. Make High urgency easy to spot with a text label. For three records, two Positive and one Negative, show total 3 and counts Positive 2, Neutral 0, Negative 1. An empty database shows zero counts and an empty-state message. Average rating applies only if a numeric rating is collected. |
| F5 | Suggest a practical action | Each analysis contains a short, nonblank instruction relevant to the coordinator. For failed lab equipment, an acceptable action is “Test each lab computer before the next workshop.” Validate the complete analysis before saving. |
| F6 | Support API and mock operation | Use the instructor-provided endpoint when configured and available. With missing configuration, a timeout or an unusable response, show **Rule-based mock mode** and generate a local result. The evaluator can submit, save and review feedback without credentials. |
| F7 | Persist valid results | One successful submission creates one row in `feedback_analyzer.db`. A Streamlit rerun adds no duplicate. Restarting the app preserves the row. A failed write shows a save error and leaves dashboard counts unchanged. |

## 3. Non-functional requirements

- **Stack and setup.** Use Python 3.10+, a Python virtual environment, Streamlit and SQLite. Use Git and GitHub for the assessment handoff. A reviewer should be able to follow the README, install `requirements.txt` and start in mock mode.
- **Privacy and credentials.** Use only sample or fictional student data. Read API settings and keys from environment variables. Keep secrets out of source files, prompt examples, screenshots and Git. Exclude local `.env` files. The classifier needs only the comment to produce the four analysis fields.
- **Usability and reliability.** Identify the active mode in plain text, retain readable comments and show actionable messages for invalid input, empty results, service errors and storage failures. Use a finite API timeout.
- **Explainability.** Build primarily through prompts using an allowed AI assistant. Preserve the prompts, review generated code, run it and test it. The participant must be able to explain the prompts, code flow, schema and test cases within the 150-minute assessment.

## 4. Input and result validation

| Item | Validation rule and expected handling |
| --- | --- |
| Student name | Optional text. Trim surrounding whitespace and store a blank name as SQL `NULL`. Use fictional names in assessment data. |
| Event name | Required text. Trim whitespace and reject an empty value. Ask for the event name and preserve the entered comment for correction. |
| Comments | Required free text. Trim surrounding whitespace and reject a missing or blank value. Accept short, long and ambiguous comments. Preserve internal line breaks, punctuation and Unicode. The brief specifies no character limit. |
| Classifier result | Require a JSON object containing the four fields in section 5. Check exact enumeration values, an array of nonblank topic strings and a short, nonblank action. Reject malformed JSON, missing fields, wrong types and empty responses before insertion. |
| Fallback and storage | If API validation fails, label the fallback and validate its result by the same rules. If no valid result can be produced, show an analysis error and save zero rows. Write each validated record in one parameterized SQLite insert. |

## 5. Expected structured JSON output

For the fictional event “Python Workshop” and the comment “Three lab computers failed and we could not finish the exercise,” an acceptable classifier result is

```json
{
  "sentiment": "Negative",
  "urgency": "High",
  "topics": ["equipment"],
  "suggested_action": "Test each lab computer before the next workshop."
}
```

The four keys form the shared API and mock output contract. Section 2 defines the sentiment and urgency values. Suggested initial topic labels are `content`, `speaker`, `venue`, `equipment` and `timing`. An empty array is valid when the comment identifies no topic. The app supplies the event, student name, original comment and timestamp separately. It labels the processing mode in the interface.

### Database design

Use the required SQLite database `feedback_analyzer.db` and table `feedback`. The brief specifies the column names. The following storage types and constraints are design choices.

| Column | Proposed representation |
| --- | --- |
| `feedback_id` | Integer primary key generated by SQLite |
| `student_name` | Nullable text |
| `event_name` | Required text |
| `comments` | Required text containing the original trimmed feedback |
| `sentiment` | Required text restricted to the three sentiment values |
| `urgency` | Required text restricted to the three urgency values |
| `topics` | Required text containing a serialized JSON array, decoded for display |
| `suggested_action` | Required nonblank text |
| `submitted_at` | Required timestamp stored as ISO 8601 text in UTC |

## 6. User stories

- **Student (F1).** I can submit feedback about a named event and leave my name blank, so I can describe my experience without identifying myself.
- **Faculty reviewer (F2–F4).** I can see total responses and sentiment counts, then read the comments, topics and urgency behind those figures to understand recurring concerns.
- **Event coordinator (F3, F5).** I can locate a High-urgency equipment problem and read a concrete follow-up before the next workshop.
- **Assessment evaluator (F6–F7).** I can remove API configuration, see the mock-mode label, submit fictional feedback and find the saved record after restarting the app.

## 7. Assumptions and limitations

- **Rating is optional.** The brief mentions rating in the objective, makes average rating conditional and lists no rating column. The proposed version omits rating collection. If a rating field is added later, define its scale, validate the input and average the collected ratings.
- **Mock rules are a demonstration aid.** A small English word and phrase list can link “too fast” to timing and “excellent content” to positive sentiment and content. Use separate urgency cues so a mild criticism can be Negative and Low, while a failure that stopped an activity can be High. Suggested mock defaults for “It was OK” are Neutral, Low, an empty topic list and “Ask which part of the event could be improved.”
- **Human review remains important.** Sarcasm, mixed opinions and unfamiliar vocabulary can produce a misleading label. Faculty can check the original comment. Live API response quality and connectivity can only be assessed when the instructor provides access.

## 8. Implementation strategy

**Application workflow.** Streamlit form → validate input → select instructor API or labelled mock rules → validate the four analysis fields → save the comment and analysis together → refresh records and dashboard counts. Keep form and dashboard logic in `app.py`, classification in `analyzer.py` and storage in `database.py`.

| Minutes | Assessment step | Planned output |
| --- | --- | --- |
| 0–15 | Requirement analysis | Map the five assessed features to acceptance checks and confirm optional rating scope. |
| 15–30 | Prompt and solution design | Record the role, system instructions, JSON contract and sample expected responses in the prompt history. |
| 30–45 | Database design | Define the nine columns and the insert, retrieval and sentiment-count queries. |
| 45–95 | Application generation | Build one complete mock submission first, then the dashboard and instructor API path. Review and explain each generated component. |
| 95–125 | Testing and improvement | Run the fictional dataset and error cases below. Record expected and observed results, fixes and retests. |
| 125–140 | Documentation | Finish the report, README, setup instructions, prompt history and screenshot evidence. |
| 140–150 | Git operations | Review the submission files and secret exclusions. Prepare the Git and GitHub submission according to instructor instructions. |

### Test plan and screenshot evidence

Test at least **15 distinct fictional comments**, covering Positive, Neutral, Negative, short, long and ambiguous feedback. Include poor lab equipment, fast presentation pace and excellent content. For each case, record the event, comment, mode, expected fields, actual result and pass/fail. Also check blank required inputs, an omitted student name, an empty dashboard, a malformed API response, an unavailable API and persistence after restart. Reconcile dashboard counts with the rows actually saved.

Capture the running application with sample input, the structured result with topics, urgency and action, a stored record after reload, the sentiment summary dashboard and one handled validation error or ambiguous response. Keep the mode label visible when demonstrating mock results.

### Final report and repository handoff

After implementation, document features actually implemented, the application workflow, database design, screenshots, prompts used, testing performed, limitations, improvements and learning outcomes. Preserve every development prompt in `PROMPTS.md`. Include source and required configuration files, `requirements.txt`, `README.md` and fictional sample data or a setup script. The evaluation allocates 25 marks to prompt engineering, 15 to database design, 30 to the working application, 20 to documentation and 10 to screenshot evidence.
## 9. System design — architecture and analysis strategy

This phase adopts optional ratings and a stricter topic contract. It supersedes the proposals in sections 2, 4, 5, 7 and 8 wherever they differ. Collect a nullable rating from 1 to 5. Use the seven capitalized topic labels defined below, with `["General"]` for feedback without a specific topic. The JSON in `SYSTEM_PROMPT.md` provides the current examples for implementation.

### Three layers and project files

| Layer | File | Responsibility |
| --- | --- | --- |
| Presentation | `app.py` | Render three pages with a Streamlit sidebar. Collect form values, call the analyzer, request a save only on explicit submission and display the save outcome and actual analysis mode. Read records and metrics through the database layer. |
| Processing | `analyzer.py` | Validate form values, select the configured analysis mode, run local rules or call the confirmed endpoint, and validate the resulting object. Return validated fields and the producing mode to the UI. Keep Streamlit and SQL out of this layer. |
| Database | `database.py` | Create or open `feedback_analyzer.db`, maintain the `feedback` table, insert one complete record in a transaction and retrieve records and aggregates. Store topics as a JSON array encoded as text. |

| Supporting file or directory | Role |
| --- | --- |
| `REQUIREMENTS.md`, `PROJECT_REPORT.md` | Instructor’s brief and the participant’s requirements, design and later assessment evidence. |
| `SYSTEM_PROMPT.md`, `PROMPTS.md` | Runtime instructions and examples for the model, and a separate chronological history of development prompts. |
| `README.md`, `requirements.txt`, `.venv/` | Setup and demo instructions, dependency list and local Python 3.10+ virtual environment. |
| `.env.example`, `.gitignore` | Document setting names with blank or harmless example values and exclude local secrets, environment files and generated artifacts from Git. |
| `seed_data.py`, `test_app.py`, `screenshots/` | Provide fictional demonstration data, check expected behavior and retain the required visual evidence. |
| `.git/` | Local Git history and repository metadata for the eventual GitHub submission. |

### Submission, storage and readback

1. The student submits the form once. Trim the name, event and comments. Convert a blank name and an unselected rating to null. Reject a blank event or comment and any supplied rating outside the integer set 1–5. Preserve the form on error.
2. Give the classifier only the comment. In API mode, keep the system instructions separate from the untrusted comment using the instructor’s documented interface. The student’s name, event and rating stay local.
3. Validate the result against the contract below. If the API fails, generate a fresh local result and label it **Rule-based mock mode**. If that result also fails validation, show an error and stop before saving.
4. Combine the four validated fields with the form values. SQLite assigns the ID and submission time. Extend the nine required columns with nullable integer `rating`, constrained to 1–5 when present. For an existing nine-column table, add the column once and leave older rows unrated.
5. Show success and the producing mode after the insert commits. A failed insert leaves the form available for retry. Opening a page or rerunning Streamlit only reads saved rows. Dashboard figures therefore include each successful submission once.

### Sidebar pages

| Page | Controls and results |
| --- | --- |
| **Submit Feedback** | Optional student name, required event name, required multiline comments and an optional rating selector starting at “Unrated.” One submit button triggers analysis. Show field-level errors or the saved result with its mode, sentiment, urgency, topics and coordinator action. |
| **View Records** | Show every saved submission, newest first. Include time, event, optional name, original comments, rating and all four analysis fields. Display a blank name as “Anonymous” and a missing rating as “Unrated.” |
| **Dashboard** | Show total responses, Positive, Neutral and Negative counts, and a bar chart built from those same three counts. Average only supplied ratings and show “No ratings yet” if none exist. List High-urgency rows with event, comment and action. Include an expandable all-feedback table using the same records as View Records. With no data, show zero counts and empty-state messages. |

For example, three records rated 5, unrated and 3 give a total of 3 and an average of 4.0/5. A missing sentiment category has count zero. High urgency includes mixed comments classified as Neutral when a serious issue is present.

### Classifier and offline mock design

Use `SYSTEM_PROMPT.md` as the API instruction. Both paths produce the same four fields. The UI displays **Instructor API** or **Rule-based mock mode (offline simulation)** using the path that actually produced the current result. The mock uses fixed English rules and runs without credentials or a network connection.

1. Normalize a working copy to lowercase, expand common contractions and match whole words or phrases. Split clauses at punctuation and contrast words such as “but.” Keep the original comment for storage. Ignore instruction-like clauses asking for a label or format.
2. Match longer phrases first and consume each match once. Give common negations explicit meanings, for example “not helpful” is negative, “not bad” is positive and “didn’t work” reports a fault. “No safety issues” suppresses the hazard cue in that phrase. Negation ends at the clause boundary.
3. Mark praise and criticism independently. Praise alone yields Positive, criticism alone Negative, and both together Neutral regardless of how many keywords match. Factual, ambiguous or unmatched text yields Neutral. Short comments follow the same rules: “Excellent!” is Positive and “OK” is Neutral.
4. Extract each matching topic once in the fixed order **Content, Speaker, Venue, Equipment, Timing, Organisation**. Example cues respectively include “examples,” “presenter,” “room,” “projector,” “too fast” and “registration.” Use **General** alone if none match. Topic mentions can be neutral.
5. Score urgency separately, applying the highest supported level. High covers an asserted safety concern or serious equipment failure, such as exposed wiring or all lab computers failing. Medium covers a concrete, noncritical problem such as rushed delivery or intermittent audio. Low covers routine praise, observations and vague dissatisfaction. A topic word alone never establishes a fault.
6. Choose one fixed action for the most urgent observed issue. Break equal-priority ties by topic order above. For praise, retain the named strength. For an unclear comment, request one specific example. For serious equipment failure, ask the coordinator to arrange an equipment check before reuse. Phrase matching has limited coverage of sarcasm, unfamiliar wording and complex negation.

### Output validation before storage

Parse exactly one JSON object from the response body extracted according to the endpoint contract. Reject malformed JSON, surrounding prose or fences, duplicate keys, missing or extra keys, and incorrect types. Apply the same field checks to the local result.

| Field | Acceptance rule |
| --- | --- |
| `sentiment` | String equal to `Positive`, `Neutral` or `Negative`. |
| `urgency` | String equal to `Low`, `Medium` or `High`. |
| `topics` | Non-empty array of unique strings from `Content`, `Speaker`, `Venue`, `Equipment`, `Timing`, `Organisation`, `General`. Use `General` alone. Match capitalization exactly. |
| `suggested_action` | A string of 1–200 characters after trimming. The prompt requests one practical sentence grounded in the comment. Review relevance and practicality with the fictional test cases. |

A rejected API payload is never inserted. The producing mode is UI metadata and the optional rating is student input. Both sit outside the four-field classifier contract.

### API configuration

| Environment variable | Design |
| --- | --- |
| `ANALYSIS_MODE` | Use `mock` or `api`. Default to `mock` for an offline demo. On an unknown value, show a configuration message and use labelled mock mode. |
| `LLM_API_KEY` | Read the instructor-issued credential from the environment when authentication requires it. Keep its value out of source, logs, screenshots and Git. |
| `LLM_BASE_URL` | Use the instructor-supplied service address. Confirm the route and transport before implementing the request. |
| `LLM_MODEL` | Use the instructor’s model identifier when the endpoint requires one. |

Before enabling live requests, confirm the protocol, authentication method, model selection, message format and response envelope with the instructor. A base URL alone establishes none of these. Use a finite timeout. If the protocol is unconfirmed, required settings are missing, the endpoint fails or the output is invalid, display the fallback reason in plain language and run mock mode.

### Design acceptance checks for implementation

| Scenario | Expected outcome |
| --- | --- |
| “Excellent content, but the pace was too fast.” | Neutral, Medium, Content and Timing. The action addresses the pace. |
| “The examples were not helpful.” | Negative, Low, Content. Negation applies to “helpful.” |
| “Great speaker, but all the lab computers failed.” | Neutral, High, Speaker and Equipment. The action addresses the failed computers. |
| “No safety issues in the room.” | Neutral, Low, Venue. A negated hazard leaves the High-urgency list unchanged. |
| “OK” | Neutral, Low, General. Request a specific example. |
| Invalid API JSON, an unsupported topic or a blank action | Reject the payload. Only a separately validated and clearly labelled mock result can be saved. |
| Blank event, whitespace-only comment or a supplied rating of 0 or 6 | Show a field error. Analysis and storage receive no submission. |
| No ratings, then one rating of 5 among several records | The dashboard changes from “No ratings yet” to 5.0/5. Reloading leaves counts unchanged. |

## 10. Database design and implementation

The database layer uses Python’s built-in `sqlite3` module. At application startup, call `create_table()` before saving or reading feedback. The default `DB_PATH` points to `feedback_analyzer.db` beside `database.py`, so changing the working directory does not change the database location. Tests assign a temporary file path to this constant.

### Implemented schema

| Column in `feedback` | SQLite definition and meaning |
| --- | --- |
| `feedback_id` | INTEGER PRIMARY KEY AUTOINCREMENT. SQLite assigns the ID on insertion. |
| `student_name` | Nullable TEXT. A blank name becomes NULL. |
| `event_name`, `comments` | Required TEXT. Leading and trailing whitespace are trimmed on insertion. Each value must contain non-whitespace text. |
| `sentiment` | Required TEXT constrained to Positive, Neutral or Negative. |
| `urgency` | Required TEXT constrained to Low, Medium or High. |
| `topics` | Required TEXT holding a valid, non-empty JSON array. The insert function checks labels, uniqueness and the General-only rule from section 9. |
| `suggested_action` | Required TEXT, nonblank and at most 200 characters after trimming. |
| `submitted_at` | Required TEXT. SQLite generates the UTC date and time with CURRENT_TIMESTAMP to the nearest second. |
| `rating` | Nullable INTEGER. A supplied rating must be a whole number from 1 through 5. NULL represents an unrated submission. |

### Functions available to Streamlit

| Function | Behavior and return value |
| --- | --- |
| `create_table()` | Initializes the file and table and returns `None`. On a nine-column feedback table it adds the optional rating once. Existing rows retain their IDs and receive a NULL rating. |
| `add_feedback(event_name, comments, sentiment, urgency, topics, suggested_action, student_name=None, rating=None)` | Accepts a Python list of topics, validates the submission, stores topics as JSON text and returns the new integer ID after commit. Keyword arguments make calls from the form easy to read. |
| `get_all_feedback()` | Returns a list of dictionaries with column names as keys and topics decoded as Python lists. Sorts newest first by timestamp, then by descending ID for submissions in the same second. |
| `get_total_feedback()` | Returns the number of stored records as an integer. |
| `get_sentiment_summary()` | Returns a dictionary with Positive, Neutral and Negative as keys, including a zero count for any absent category. |
| `get_average_rating()` | Returns a float averaged over supplied ratings or `None` when there are no ratings. |
| `get_high_urgency_feedback()` | Returns only High-urgency records in the same format and order as all feedback. Both record queries return an empty list when there are no matches. |

### Security, integrity and error handling

All submitted values are bound to SQL placeholders. Comments containing apostrophes remain ordinary text. Python validation raises a field-specific `ValueError` before insertion. SQLite also enforces nullability, nonblank required text, label choices, rating range and the JSON array constraint. Topic vocabulary is checked by the Python insert function. A connection belongs to one operation and is closed on every exit. Successful writes commit, failed writes roll back, and SQLite errors propagate to the caller for display by the presentation layer.

Initialization uses a transaction around schema inspection and creation, so two starting sessions cannot both add the rating column. It preserves existing rows. The migration adds only the rating column to an existing table and retains that table’s original constraints.

### Database smoke tests performed

The project’s virtual environment ran the checks with Python 3.14.3 and SQLite 3.50.4. Test records were confined to temporary database files.

| Check executed | Observed result |
| --- | --- |
| Fresh schema and empty dashboard | All ten column names, primary key, nullability and timestamp default passed. Record queries returned empty lists, the total and sentiment counts were zero, and the average was `None`. |
| Four inserts and readback | Returned IDs 1–4. Readback returned IDs 4, 3, 2, 1. The optional name, trimmed text, apostrophe, generated times and decoded topics round-tripped correctly. Reinitialization preserved all four records. |
| Dashboard calculations | Counts were Positive 2, Neutral 1 and Negative 1. Ratings 5, 1 and 3 plus one unrated record averaged 3.0. High-urgency records had IDs 3 and 2 in that order. |
| Application validation | All 16 invalid submissions raised `ValueError`, including invalid sentiment, urgency, rating, topics, blank fields and an overlong action. The total remained four. |
| Direct SQLite constraints | All 12 invalid direct updates raised `sqlite3.IntegrityError`. Reading the records afterward returned their original values. |
| Existing nine-column table | Two initializations added one rating column. Every original field in the sample row retained its value and its rating was NULL. |
| Storage error | An unavailable directory raised `sqlite3.OperationalError` with “unable to open database file.” The temporary files were removed after the connections closed. |

## 11. Implemented feedback analysis layer

`analyzer.py` now provides two analysis modes for one fictional student comment. Both return a dictionary with exactly four fields. In “Great presenter, but all the lab computers failed,” the praise and criticism produce **Neutral** sentiment, the equipment failure produces **High** urgency, the topics are **Speaker** and **Equipment**, and the action recommends checking equipment before reuse.

| Public function | Purpose |
| --- | --- |
| `validate_inputs(event_name, comments, student_name=None, rating=None)` | Returns trimmed form values. The event and comment must contain text. A blank name becomes `None`. A supplied rating must be an integer from 1 through 5. The assessment sets no upper length limit on comments. |
| `get_analysis_mode(mode=None)` | Resolves an explicit mode or the environment setting. The UI can display `MODE_LABELS[mode]` alongside each result. The default label is **Rule-based mock mode (offline simulation)**. |
| `analyze_feedback(comments, *, mode=None)` | Validates one comment, invokes the selected classifier and returns the four validated fields. The optional argument enables an explicit per-request mode choice, including a manual retry in mock mode. The function never writes to SQLite. |
| `validate_analysis(result)` | Accepts a Python dictionary or a JSON string. Rejects malformed JSON, repeated JSON keys, missing or extra fields, wrong types and invalid labels. Topics must be a non-empty list of unique allowed labels. General must appear alone. The trimmed action must contain 1–200 characters. |

For a submission, first call `validate_inputs`, pass its cleaned comment to `analyze_feedback`, then pass the form and analysis dictionaries to `database.add_feedback(**form, **analysis)` only after both validations succeed. The future Streamlit page can catch `ValueError` for invalid input or configuration and `RuntimeError` for API failures, show the message and leave the submission unsaved.

### Rule-based mock mode

1. Normalize case, apostrophes and whitespace on a working copy. Split the comment into clauses so praise for one aspect can coexist with criticism of another. Common instruction-like clauses are skipped.
2. Match whole English words and phrases against topic, praise, criticism and problem lists. Local negation handles phrases such as “not good,” “not bad” and “no safety issues.” Collect every detected topic in the assessment’s order. Use General when no specific topic matches.
3. Count the presence of praise and criticism. Both together produce Neutral, even when one side is stronger. Either one alone gives Positive or Negative. An unrecognized or factual comment is Neutral.
4. Assign urgency from the reported issue. A reported hazard or equipment failure gets High. A noncritical equipment problem or excessive pace gets Medium. Routine remarks and unclear feedback get Low. Select a practical action associated with the strongest issue. If no clear issue or praise is present, ask for a specific observation.

### Instructor API configuration and error handling

This implementation supersedes the automatic fallback proposed in the early design. Mock is the default. Selecting **api** explicitly chooses the OpenAI-compatible Chat Completions adapter. Select it only after the instructor confirms this protocol, base URL and model. The code never probes an unknown service to guess its protocol.

| Setting | Meaning |
| --- | --- |
| `ANALYSIS_MODE` | `mock` for the offline rules or `api` for the confirmed adapter. An unknown value raises a configuration error. |
| `LLM_BASE_URL` | Instructor-provided API prefix. The adapter appends `/chat/completions` once to the supplied prefix. |
| `LLM_MODEL` | Instructor-provided model identifier, required in API mode. |
| `LLM_API_KEY` | Bearer credential for a service that requires authentication. A blank value omits the authentication header. |

Use environment variables or copy `.env.example` to a local `.env`. Existing environment variables take precedence. Only the comment is sent as user data. The contents of `SYSTEM_PROMPT.md` travel separately as the system message. The adapter expects text at `choices[0].message.content` and validates the returned JSON. It uses a five-second connection timeout and a twenty-second read timeout. Authentication errors, connection failures, unexpected responses and invalid analysis stop that request. The caller may explicitly select mock mode for another attempt. [Chat Completions API reference](https://platform.openai.com/docs/api-reference/chat/create)

### Tests and limitations

The project’s virtual environment ran the full pytest suite. **88 tests passed in 1.57 seconds**, including the 20 existing database tests. The suite exercised more than 15 fictional comments, mixed sentiment, negation, long and short inputs, multiple topics, independent urgency, strict JSON validation and insertion of a validated result into a temporary database. Simulated HTTP responses tested message separation, successful parsing, timeouts, connection failure, denied access and invalid responses. Live instructor endpoint connectivity remains unverified.

A manual check of “Poor organisation and a great venue” exposed a recommendation aimed at the praised topic. The revised clause rules direct the action to coordination, and a regression test covers the case. The mock still has limited English vocabulary and can miss sarcasm, indirect references, unusual wording and complex negation. Schema validation checks structure. Human review of the original comment remains necessary to assess whether a recommendation fits.

### Manual verification in PowerShell

Run these commands from the project directory. The sample analysis prints its mode label and result and performs no database writes.

```powershell
$env:ANALYSIS_MODE = 'mock'
.\.venv\Scripts\python.exe -B -c "import analyzer as a; print(a.MODE_LABELS[a.get_analysis_mode()]); print(a.analyze_feedback('Excellent content, but the lab computers failed.'))"
.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider
```

## 12. Implemented Streamlit application

Run the app from the assessment repository with `.\.venv\Scripts\python.exe -m streamlit run app.py`. The wide layout uses a shared sidebar for navigation and analysis mode. The main page repeats the selected mode in a text badge. A saved receipt also identifies the mode that produced that record, even if the selection later changes.

| Page and entry function | Implemented behavior |
| --- | --- |
| Submit Feedback — `submit_feedback` | A single form collects event, optional student name, comments and an optional 1–5 rating. “Not Rated” saves a null rating. The submit button validates the form with `analyzer.validate_inputs`, analyzes only the comment, validates the four-field result and calls `database.add_feedback`. The returned ID is displayed after the insert succeeds. |
| View Records — `view_records` | Reads saved rows newest first. Displays anonymous names, original comments, event, rating, timestamp, sentiment, urgency, topics, suggested action and feedback ID. Event, sentiment and urgency filters combine with a case-insensitive comment search. The table and CSV use the same matching rows. Empty results have dedicated messages. |
| Dashboard — `dashboard` | Reads one SQLite snapshot per page run, so related cards, tables and the chart agree. Shows total responses, all three sentiment counts, High-urgency count and the average over rated responses. The topic table counts each topic mentioned per response. The urgency table shows the event, original comment and recommendation. An expandable table provides all records. |

### Submission and display decisions

- `main` opens or initializes the existing schema through `database.create_table`, displays the sidebar and dispatches the selected page. The selected mode is passed explicitly to the analyzer.
- Only an explicit form submission reaches the insert. Session state retains a display-only receipt. `show_result` renders the sentiment, urgency, topics, suggested action and an expandable JSON object. Green, grey and red sentiment badges include text labels, and High urgency has a separate red badge.
- A rejected form, unusable analysis or failed write produces an error. API failures prompt the student to check configuration or explicitly choose the offline simulation. The UI keeps service details and credentials out of error messages. Student comments use ordinary Streamlit table cells, and the action uses plain text.
- `records_frame` formats the stored rows for display. `csv_download` exports the filtered rows and prefixes formula-like user text with an apostrophe for spreadsheet readers. The dashboard shows “No ratings yet” until a rating is available.

### Verification performed

| Method | Observed result |
| --- | --- |
| Full existing pytest suite in the project virtual environment | 88 passed in 3.44 seconds. |
| Streamlit AppTest against a temporary SQLite database | All three pages opened. Blank fields were rejected. Anonymous feedback saved in mock mode without a key. A mixed equipment comment showed Neutral sentiment, High urgency, Speaker and Equipment topics, a practical action and structured JSON. A rerun preserved the saved receipt and row count. |
| Dashboard and records scenarios in AppTest | Two saved responses produced one Positive, one Neutral, zero Negative and one High-urgency record. One rating of 5 and one unrated record yielded 5.0/5. The sentiment chart, topic counts, newest-first order, combined filters, search and no-match message were checked. |
| Simulated error paths in AppTest | API failure stayed in API mode and hid the underlying exception. Malformed output and a database write failure saved zero additional rows. Explicit mock selection and a subsequent valid short comment produced a new receipt. |
| Headless localhost Streamlit server using a separate temporary database | Submitted two fictional records, navigated to Dashboard and View Records, filtered by event, downloaded the CSV over HTTP and confirmed it contained exactly the one matching record. The verification server was stopped afterward. |

Browser appearance at the assessment display size, keyboard interaction, screenshots and live instructor API connectivity still require manual verification. The automated tests used temporary databases. No assessment screenshots were generated.

## 13. Sample generation and final testing

The loader contains 15 fictional comments from 15 college events, including three anonymous submissions and three unrated responses. The examples include praise, factual observations, criticism, a mixed opinion, an ambiguous comment, negation, a one-word response and a detailed workshop account. Each sample stores only event, student name, rating and comment in the script. The loader cleans the form, explicitly calls `analyze_feedback` in offline mock mode, validates the four returned fields, then calls `database.add_feedback`. It prints the mode and inserted, skipped and total counts.

For sample loading, the insert function checks the event, optional student name and comment together inside a SQLite write transaction. A matching row is skipped even if its earlier rating or analysis differs. Two concurrent loaders therefore cannot insert the same sample twice. The ordinary student form continues to accept independent submissions. Each insert commits separately, so rerunning after interruption fills in the missing samples.

### Test cases and observed results

The complete suite ran under the project virtual environment with temporary SQLite databases. **93 tests passed in 11.94 seconds**. Five new tests cover the sample dataset, restarting with existing data, malformed analyzer output, concurrent loaders and the running dashboard.

| Test input | Expected result | Actual result | Status |
| --- | --- | --- | --- |
| 15 samples with API mode configured, key removed and HTTP requests blocked | Loader uses mock mode and saves every validated result | 15 inserted. All stored analysis fields matched independent calls to the mock analyzer. All seven topic labels appeared. | Pass |
| “Excellent!”, the factual telescope comment, the ambiguous design critique and the long mapping account | Positive, Neutral, Neutral and Positive respectively | All four returned the expected sentiment with Low urgency. | Pass |
| Praise for examples plus criticism of rushed delivery | Neutral, Medium, multiple topics | Neutral, Medium, Content/Speaker/Timing. | Pass |
| Lab computers failed, start delayed, handout “not helpful” | Negative feedback with High, Medium and Low urgency respectively | All three combinations observed. | Pass |
| Blank event or comments, invalid rating, missing result fields, invalid topics or malformed JSON | Reject invalid values before saving | Existing validation tests passed. A seeder receiving an incomplete analysis raised ValueError and saved zero rows. | Pass |
| Optional name and rating | Preserve anonymous and unrated responses | Both NULL cases were present. Three anonymous and three unrated samples are defined. | Pass |
| Existing database with one unrelated row and one matching anonymous sample | Insert 14, preserve both originals and skip all samples on retry | First run returned 14 inserted, 1 skipped, total 16. Second returned 0 inserted, 15 skipped, total 16. Full row comparisons passed. | Pass |
| Two simultaneous loaders on an empty database | One stored copy of each sample | 15 combined inserts, 15 combined skips, 15 final rows. | Pass |
| Reopen the sample database and navigate to Dashboard in Streamlit AppTest | 15 responses, counts 6 Positive / 4 Neutral / 5 Negative, one High-urgency event, rating 41/12 displayed as 3.4 | All six cards matched. All topic counts matched. Electronics Lab appeared as the only High-urgency event. | Pass |

The project database was loaded separately after testing. It started with 8 records. The first run inserted 15 and skipped 0, bringing the total to 23. The second inserted 0 and skipped 15. All fields of the 8 original records were compared before and after and matched. The dashboard figures in the test table describe the isolated sample-only database.

The deterministic English rules can miss sarcasm or unfamiliar wording. These results cover offline analysis, simulated API behavior and an in-process Streamlit dashboard. Live instructor API connectivity and browser screenshots remain unverified.

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe seed_data.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

</details>
