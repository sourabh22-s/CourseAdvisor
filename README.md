# BrightPath Course Advisor

## Problem
Prospective learners often need help choosing a course that matches their background and career goal. BrightPath Course Advisor answers from a fixed training catalogue so that fees, dates and course details are not made up.

## Features
- Streaming chat interface built with Streamlit chat components.
- Course recommendations grounded only in `data/courses.json`.
- Configurable response creativity and a new-conversation control.
- Token usage shown for the latest answer.
- Friendly messages for common connection and service errors.

## Architecture
- `app.py`: Streamlit UI and session-state conversation history.
- `advisor.py`: environment settings, Azure OpenAI client, catalogue prompt assembly, Responses API streaming and error mapping.
- `prompts/system_prompt.md`: advising role and guardrails.
- `data/courses.json`: the eight-course source of truth.
- `check_connection.py`: one-shot non-streaming connection check.

The app sends at most the latest 20 chat messages (ten user/assistant exchanges) with each request. The system instructions include the catalogue on every request. Responses are requested with `store=False`.

## How to run

1. Install Python 3.11 or newer.
2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\\Scripts\\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and fill in your Azure OpenAI endpoint, API key and deployment name. Keep `.env` private; it is ignored by Git.
5. Test the connection:

   ```bash
   python check_connection.py
   ```

6. Start the app:

   ```bash
   streamlit run app.py
   ```

7. Try: `I'm a BCom student and want a data job`. The advisor should match your goal to relevant catalogue courses and quote their listed fees and next batch dates.

## What I learned
_Fill this section in as you build:_
- How a Streamlit chat app stores conversation state.
- How the OpenAI Python SDK calls Azure OpenAI through the v1 Responses API.
- How streaming events become text in the UI.
- Why grounding answers in a catalogue and keeping secrets in environment variables matters.
