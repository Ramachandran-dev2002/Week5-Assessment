Run from project root: `uvicorn task1_app.main:app --reload --app-dir "Task 1 - SDK Streaming and Cost"`
Test SSE: `curl -N -X POST http://127.0.0.1:8000/chat/stream -H "Content-Type: application/json" -d "{\"prompt\":\"Say hello\"}"`
Endpoints: POST `/chat/openai`, POST `/chat/claude`, POST `/chat/stream`, GET `/usage`.
Run `python compare_streaming.py` inside this folder to measure live provider timing.
