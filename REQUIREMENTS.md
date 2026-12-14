STUDENT FEEDBACK SENTIMENT ANALYZER
AI-ASSISTED SOFTWARE ENGINEERING ASSESSMENT
Difficulty Level: BASICS TO INTERMEDIATE
Duration: 150 Minutes

DEVELOPMENT APPROACH
====================================================
Use GitHub Copilot, Claude Code, ChatGPT, Gemini or VS Code Chat. Build the solution primarily through prompting and AI-assisted development. You must review, run and test the generated code; do not submit code that you cannot explain.

TECHNOLOGY STACK
====================================================

Mandatory:
- Python 3.10+
- Streamlit
- SQLite
- Python Virtual Environment
- Git and GitHub

AI Tools Allowed:
- GitHub Copilot
- Claude Code
- ChatGPT
- Gemini
- VS Code Chat

LLM Integration:
- Use an instructor-provided model endpoint / API key if available.
- Keep API configuration in environment variables.
- If an API is not available, implement a clearly labelled mock-response mode so that the application remains testable.
- Never hard-code or commit API keys.

BUSINESS SCENARIO
====================================================
A college collects feedback after workshops, technical events and guest lectures. Faculty members
receive many comments and find it difficult to identify common concerns quickly. The college wants a
small application that classifies feedback sentiment, extracts topics and highlights comments that
may need attention.

OBJECTIVE
====================================================
Build a feedback analysis application that stores comments and converts unstructured text into
structured fields such as sentiment, rating, topics and suggested action.

DATABASE REQUIREMENTS
====================================================
Create database: feedback_analyzer.db
Create table: feedback
Columns:
- feedback_id
- student_name
- event_name
- comments
- sentiment
- urgency
- topics
- suggested_action
- submitted_at

FUNCTIONAL REQUIREMENTS
====================================================
FEATURE 1: Submit Feedback
Accept student name (optional), event name and free-text feedback.

FEATURE 2: Sentiment Classification
Classify each comment as Positive, Neutral or Negative. Use a defined output schema.

FEATURE 3: Topic and Urgency Extraction
Identify topics such as content, speaker, venue, equipment or timing. Assign urgency as Low, Medium
or High.

FEATURE 4: Feedback Dashboard
Display all feedback and calculate total responses, sentiment counts and average rating if a rating
field is collected.

FEATURE 5: Suggested Action
Generate a short, practical action for the event coordinator. Validate the output before saving it.

SAMPLE TEST DATA
====================================================
Test with at least 15 feedback comments: positive, neutral, negative, short, long and ambiguous
comments. Include comments mentioning poor lab equipment, fast presentation pace and excellent
content.

EXPECTED WORKFLOW
====================================================

Step 1: Requirement Analysis
Step 2: Prompt and Solution Design
Step 3: Database / Knowledge Design
Step 4: Application Generation
Step 5: Testing and Improvement
Step 6: Documentation
Step 7: Git Operations

SUBMISSION GUIDELINES
====================================================

1. PROMPT HISTORY
Participants must maintain all prompts used during development.

Example:
- Prompt 1 - Requirement Analysis
- Prompt 2 - System Prompt / Agent Instruction Design
- Prompt 3 - Database or Knowledge-Base Design
- Prompt 4 - Application and Feature Generation
- Prompt 5 - Testing, Debugging and Improvement

2. DOCUMENTATION REQUIREMENTS

Project report should include:
1. Problem Statement
2. Features Implemented
3. Application Architecture / Workflow
4. Database or Knowledge-Base Design
5. Screenshots
6. Prompts Used
7. Testing Performed
8. Limitations and Improvements
9. Learning Outcomes

3. SCREENSHOT EVIDENCE REQUIRED
Submit screenshots that demonstrate:
1. Application running successfully
2. Records / knowledge successfully stored or loaded
3. Main feature working with sample input
4. Output, summary or agent execution result
5. Validation, error handling or approval flow (where applicable)

4. CODE AND REPOSITORY
- Submit all source code and required configuration files.
- Include requirements.txt and README.md.
- Do not upload API keys, passwords or other secrets to Git.
- Include sample data or a setup script so the evaluator can run the project.

SCREENSHOT EVIDENCE REQUIRED
====================================================
Feedback stored; structured sentiment output; topics and urgency visible; sentiment summary
dashboard; invalid or ambiguous response handled.

EVALUATION CRITERIA (100 MARKS)
====================================================

PROMPT ENGINEERING - 25 Marks
- Requirement / Role Definition Prompt: 5
- System Prompt / Workflow / Schema Design Prompt: 5
- Code Generation Prompt: 10
- Testing and Improvement Prompts: 5

DATABASE / KNOWLEDGE DESIGN - 15 Marks
- Database / Knowledge-Base Creation: 5
- Schema / Data Organisation: 5
- Data Storage, Retrieval and Validation: 5

WORKING APPLICATION - 30 Marks
- Main Input / Request Feature: 10
- Core Processing / AI Feature: 5
- Results / Records View: 5
- Summary / Tool / Workflow Feature: 5
- Validation / Error Handling / Safety Feature: 5

DOCUMENTATION - 20 Marks
- Project Report: 10
- README and Setup Instructions: 10

SCREENSHOT EVIDENCE - 10 Marks
- All Required Screenshots Submitted: 10

IMPORTANT NOTES
====================================================
- Use sample or fictional student data only.
- Validate user inputs and handle empty results and errors gracefully.
- Store secrets in environment variables; never commit .env files or API keys.
- The application must remain demonstrable in mock mode if an external LLM API is unavailable.
- Be prepared to explain the prompts, code flow, database design and test cases during evaluation.
