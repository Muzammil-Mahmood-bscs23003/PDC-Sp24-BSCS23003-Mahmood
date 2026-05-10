from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.circuit_breaker import BreakerState, CircuitBreaker
from app.resilience import inject_student_header


class LLMRequest(BaseModel):
    prompt: str


class LLMClient:
    async def generate(self, prompt: str) -> str:
        raise TimeoutError("External LLM did not respond in time")


def create_app() -> FastAPI:
    app = FastAPI(title="StudySync Resilience Demo")
    app.state.llm_breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=5.0)
    app.state.llm_client = LLMClient()

    @app.middleware("http")
    async def add_student_header(request: Request, call_next):
        try:
            response = await call_next(request)
        except HTTPException as exc:
            response = JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
        except Exception:
            response = JSONResponse(status_code=500, content={"detail": "Internal Server Error"})
        inject_student_header(response.headers)
        return response

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/")
    async def root() -> dict[str, str]:
        return {
            "message": "StudySync Resilience Demo is running",
            "docs": "/docs",
            "health": "/health",
            "llm": "/llm/generate",
        }

    @app.get("/llm/status")
    async def breaker_status() -> dict[str, str]:
        breaker: CircuitBreaker = app.state.llm_breaker
        return {"state": breaker.state().value}

    @app.post("/llm/generate")
    async def generate(request: LLMRequest) -> dict[str, str | bool]:
        breaker: CircuitBreaker = app.state.llm_breaker
        client: LLMClient = app.state.llm_client

        async def fallback() -> str:
            return f"Fallback response for: {request.prompt}"

        result = await breaker.call(client.generate, request.prompt, fallback=fallback)
        return {
            "response": result,
            "fallback_used": result.startswith("Fallback response for:"),
            "breaker_state": breaker.state().value,
        }

    return app


app = create_app()
