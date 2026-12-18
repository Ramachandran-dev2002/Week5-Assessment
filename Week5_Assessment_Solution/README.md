# Week 5 – Weekly Assessment

Four task-wise Python solutions matching the supplied three-page assessment.

## Folders
- Task 1 – SDK Calls, Streaming and Cost
- Task 2 – Reliability: Retries and Async
- Task 3 – Tools and Conversation Memory
- Task 4 – Secured FastAPI Backend with Tests

## Setup
1. Create and activate a Python virtual environment.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add provider API keys.
4. Run the task tests from each task folder with `pytest -q`.

Task 1 API: `uvicorn task1_app.main:app --reload --app-dir "Task 1 - SDK Streaming and Cost"`
Task 4 API: `uvicorn task4_app.main:app --reload --app-dir "Task 4 - Secured FastAPI Backend"`

Provider calls need valid keys. Unit tests use mocks or local test data and do not need paid API calls. Timing depends on network and provider load; assessment example timings are not hard-coded. Do not commit `.env` or real keys.
