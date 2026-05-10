# Muzammil Mahmood BSCS23003
# StudySync Resilience Demo

Minimal FastAPI project for the PDC assignment.

## What is implemented
- Custom `X-Student-ID: BSCS23003` middleware on every API response.
- Circuit breaker with fallback for the simulated external LLM.
- Tests that prove the fallback path handles repeated LLM failures.

## Run tests
```bash
pytest
```

## Run the app
```bash
uvicorn app.main:app --reload
```

## Demo endpoint
- `POST /llm/generate` with JSON like `{"prompt": "Summarize chapter 1"}`.
- After repeated failures, the breaker opens and returns the fallback response immediately.
