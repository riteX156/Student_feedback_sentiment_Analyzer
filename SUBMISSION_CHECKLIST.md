# Student Feedback Sentiment Analyzer — submission checklist

**Provisional assessment: 93/100 for the local working folder.** This estimate applies the [original marking scheme](REQUIREMENTS.md). A Git-only handoff currently omits several assessment files. Marks are an evaluator’s judgement, not a college-issued grade.

| Category | Estimate |
| --- | ---: |
| Prompt Engineering | 24/25 |
| Database / Knowledge Design | 15/15 |
| Working Application | 30/30 |
| Documentation | 18/20 |
| Screenshot Evidence | 6/10 |
| **Total** | **93/100** |

## Criterion-by-criterion review

| Rubric requirement | Status and marks | Supporting evidence | Missing evidence or required improvement |
| --- | --- | --- | --- |
| Requirement / role definition prompt | Partial history, 4/5 | [Prompt history](PROMPTS.md), [report](PROJECT_REPORT.md) | The first entry defines a role and analysis task but refers to a previously supplied problem statement. Recover the distinct original Codex Prompt 1 and its brief-location follow-up. |
| System prompt, workflow and schema design | Complete, 5/5 | Prompt 2, [system instructions](SYSTEM_PROMPT.md), [validator](analyzer.py) | Four fields, allowed labels, mixed sentiment, independent urgency and untrusted comments are specified. |
| Code generation prompts | Complete, 10/10 | Prompts 3–6 cover storage, analysis, Streamlit and sample loading. | The implementation requests and outputs are identifiable. |
| Testing and improvement prompts | Complete, 5/5 | Database Testing entry, Prompts 4–6, [regression tests](test_app.py) | A documented mixed-topic action error has a regression test. |
| Database creation | Complete, 5/5 | [Database module](database.py), [repeatable loader](seed_data.py) | Startup and seeding both initialize the required database and table. |
| Schema and data organisation | Complete, 5/5 | Database DDL and report §8 | All nine required columns are present, plus nullable integer rating. JSON topic storage, enumerations and primary key are documented. |
| Storage, retrieval and validation | Complete, 5/5 | Database insert/read functions and persistence tests | Parameter binding, rollback/close, newest-first ordering, invalid ratings and preservation on repeated sample loads are covered. |
| Main input feature | Complete, 10/10 | [Submit form](app.py), [running form image](screenshots/submit-feedback.png) | Optional student name and rating, required event and comments, explicit submit and saved-ID receipt are implemented. |
| Core processing | Complete for permitted mock pathway, 5/5 | Analyzer, system prompt, seed coverage tests | Sentiment, multiple topics, independent urgency and practical action use a shared validated schema. Live instructor API connectivity remains unverified. Offline mock mode satisfies the brief when an API is unavailable. |
| Results / records view | Complete, 5/5 | [Records image](screenshots/view-records.png), records page in app.py | Displays original and analyzed fields. Filters and CSV export are implemented. |
| Summary / workflow | Complete, 5/5 | [Dashboard image](screenshots/dashboard.png), seeded dashboard AppTest | Totals, all three sentiment counts, average over rated responses, topics and High-urgency rows are present. |
| Validation / error handling / safety | Complete, 5/5 | Input/output validators, DB constraints, UI error handling, failure-path tests | Invalid results are rejected before insertion. An API failure requires explicit mock selection to retry offline. UI evidence is assessed separately below. |
| Project report | Partial, 8/10 | [Academic report](PROJECT_REPORT.md), §§1–16 and development appendix | The problem, features, architecture, schema, prompt history, tests, limitations and learning outcomes are documented. Update current §11 and its outstanding-evidence summary after the README captures, embed figures and complete cover details. Preserve dated historical observations. |
| README and setup | Complete locally, 10/10 | [README](README.md), [pins](requirements.txt), [.env.example](.env.example) | Documents download, Windows setup, direct interpreter launch, seeding, tests and both modes. Include the untracked README in the eventual handoff. |
| All required screenshots | Partial, 6/10 | The three README figures linked above | Startup, loaded records and sentiment summary are visible. The empty form does not demonstrate a processed input. Capture a saved receipt with sentiment, urgency, topics, action and expanded JSON, plus an invalid-input message or clearly handled ambiguous response. |

## Verification record

- **Automated suite:** `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` completed with **93 passed in 9.83 seconds**. The suite uses temporary databases, simulated API calls and a seeded Streamlit dashboard test. A passing suite establishes the tested behavior. Classification accuracy on unseen feedback and the student’s viva performance are separate assessments.
- **Sample data:** The loader includes 15 fictional comments spanning short, long, positive, neutral, negative, ambiguous and mixed feedback, excellent content, poor lab equipment and fast pace. Seed tests cover all sentiment and urgency categories, seven topics, repeat loads and concurrent insertion.
- **Stack and workflow:** Python, Streamlit, SQLite, a local virtual environment and Git are present. The implementation and prompt history cover analysis, solution and schema design, generation, testing and documentation. GitHub delivery is pending verification.
- **Documentation accuracy:** README and the final report describe the three implemented pages, rating behavior, explicit offline selection after API errors, and actual storage and analysis contracts. Earlier proposals are labelled historical in the appendix. Report §11 predates the README screenshots. The report’s earlier pytest runtime is a historical result, not an inconsistency with this run.
- **Screenshot paths:** All three README relative image paths resolve to valid 1500 × 1100 PNG files. The report currently embeds no screenshot. Git shows the screenshot folder as untracked.
- **Ignore rules and secrets:** `git check-ignore -v --no-index` confirmed rules for `.env`, `.env.local`, the local virtual environment, the SQLite database, its WAL file and Streamlit secrets. The rules also list database journal and SHM files. The negated rule permits the tracked blank configuration template. The inspected Git index contains none of those local secret or database files. Git ignore rules match paths, not API key contents. A credential pasted into tracked Python, Markdown or an arbitrary filename such as `api_key.txt` can still be staged. Keep credentials in the local environment and inspect the final staged diff privately. This review makes no claim about all historical Git objects.
- **Repository delivery:** The current index contains the Python modules, tests, dependency pins, system prompt and placeholder configuration. The report and prompt history have working-tree changes. README, the assessment brief and screenshots are untracked. No Git remote was listed. A local Git repository alone does not demonstrate GitHub submission.

## Prompt chronology

The existing sequence is requirement analysis → architecture and system prompt → database implementation → Database Testing → analyzer → Streamlit → sample generation and final testing → final report → README → this review. The separate Database Testing entry belongs between Prompts 3 and 4. Prompt 6 records its continuation. The original rubric’s numbered prompt list is illustrative.

The first repository entry and the original Codex request are distinct. Retrieve the exact message beginning “Act as a senior software engineer and business analyst.” that directs Codex to read REQUIREMENTS.md and save the analysis in PROJECT_REPORT.md. An earlier workspace copy of PROMPTS.md also contains that request under “Codex Prompt 1 - Requirement Analysis”. Retrieve the subsequent message supplying the actual REQUIREMENTS.md path and requesting reconciliation. Preserve the existing entry, identify provenance, and place the recovered material before Prompt 2. The earlier “previously provided problem statement” has no separately identifiable verbatim entry here. Check the original chat for it. No missing historical text has been reconstructed for this review.

## Remaining submission tasks

- [ ] Recover the original Prompt 1 and brief-location follow-up from the chat and reconcile the initial history.
- [ ] Fill in the student name, USN, branch and semester on the cover.
- [ ] Capture a successful sample submission with expanded output and a validation or ambiguous-input case. Use fictional feedback and include the visible mode.
- [ ] Update the report’s screenshot section and figure references to match the delivered evidence.
- [ ] Verify the final ZIP or GitHub checkout includes the brief, README, current report and history, screenshots, source, tests, dependency pins, configuration template, seeder and this checklist.
- [ ] Complete the college’s GitHub handoff when authorized. Confirm access from the evaluator’s account and rehearse explaining the prompts, code flow, database and test cases.

## Final submission verification — 14 December 2026

**Decision:** The local application passes functional verification in the assessment’s permitted offline mode. The current Git snapshot is incomplete as a submission package. The criterion-by-criterion findings above still apply. This verification supersedes the earlier note that a historical Git content scan had not been performed.

| Release check | Actual result |
| --- | --- |
| Mandatory features and files | All five features in REQUIREMENTS.md are implemented. The submission form accepts an optional student name, event and comments. Analysis yields sentiment, topics, urgency and a validated action. SQLite provides persistence. The dashboard shows totals, counts and the average of supplied ratings. The four runtime/seed modules, test suite, system prompt, dependencies and configuration template are present. |
| Environment and installation | All 40 exact pins in requirements.txt matched installed package metadata. The existing virtual environment’s `python -m pip check` reported no broken requirements. README documents Python 3.14 on Windows, environment creation, CMD and PowerShell activation, installation from the pins, standalone interpreter commands, seeding, tests and Streamlit startup. Verification used the existing environment. A clean installation from the public package index was not exercised in this run. |
| Full automated suite | `.\.venv\Scripts\python.exe -B -m pytest -q -p no:cacheprovider` completed with **93 passed in 8.42 seconds**. |
| Extra end-to-end smoke check | Streamlit AppTest ran all three pages against temporary SQLite storage with the API key removed and HTTP calls blocked. A mixed comment produced Neutral, High and Speaker/Equipment. The form saved one row, View Records displayed it and Dashboard showed one High-urgency response. |
| Reproducible fictional dataset | Ran seed_data.py twice in a fresh temporary project copy without an API key. The seeder explicitly used mock even with API mode requested by the environment. First run: 15 inserted, 0 skipped. Second: 0 inserted, 15 skipped. SQLite held 15 distinct comments, including short, long, ambiguous, mixed and negative cases. Totals were 6 Positive, 4 Neutral, 5 Negative and 10 Low, 4 Medium, 1 High. |
| Report and screenshot evidence | All nine report subjects in the brief are represented across the 16 final-report sections. The report still needs student details and current screenshot figures. Every embedded screenshot path in the project Markdown was checked and all three README PNGs decoded successfully. The current images cover startup, loaded records and dashboard. Capture a processed input with expanded JSON, topics, urgency and action, plus a validation or ambiguous-input case. |
| Prompt chronology | The existing entries run from requirement analysis through Prompt 10, with Database Testing between Prompts 3 and 4. The original Codex requirement-analysis request and subsequent brief-location correction are still absent as verbatim entries in this repository. See the recovery task above. |
| Git status and history | Local branch main, HEAD 3809828, six commits reachable from local refs, eleven indexed files and no configured remote. The README, REQUIREMENTS.md, this checklist and screenshots/ are untracked. PROJECT_REPORT.md and PROMPTS.md have working-tree changes. A checkout of HEAD omits these release materials or carries older versions. |
| Credential and sensitive-file checks | Scanned 23 distinct historical file blobs across all six reachable commits, commit messages, indexed and working copies of tracked files, and the untracked README, brief and checklist. Tested common provider token formats, private-key headers, literal secret/password assignments, bearer tokens, credential-bearing URLs and sensitive filenames. **Zero pattern or sensitive-path findings.** Pattern matching cannot rule out arbitrary unlabelled or encoded secrets. Scope was the local repository and reachable history. |
| Ignore rules | Git confirmed exclusions for .env, .env.local, .streamlit/secrets.toml, .venv/, venv/, Python/pytest caches, bytecode, the local .db file and journal/WAL/SHM files. The blank .env.example template is eligible for tracking. The index and checked historical trees contain no flagged sensitive paths. |
| Remaining delivery checks | Complete the evidence and prompt-history tasks above, package the current working files and confirm the evaluator can access the eventual handoff. Live instructor connectivity and the student's viva remain unverified. |

**Local submission inventory:** Include app.py, analyzer.py, database.py, seed_data.py, test_app.py, requirements.txt, .env.example, .gitignore, REQUIREMENTS.md, SYSTEM_PROMPT.md, README.md, PROJECT_REPORT.md, PROMPTS.md, SUBMISSION_CHECKLIST.md and the screenshots directory. The evaluator can recreate the database with the seeder. Keep credentials, local databases, virtual environments and caches out of the package.
