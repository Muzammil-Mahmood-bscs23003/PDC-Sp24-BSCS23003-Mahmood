from __future__ import annotations

import time

from fastapi import FastAPI


app = FastAPI(title="StudySync Before Fix Demo")


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "This is the broken pre-fix demo",
        "endpoint": "/llm/generate",
        "note": "This route blocks synchronously before timing out",
    }


@app.post("/llm/generate")
def generate() -> dict[str, str]:
    time.sleep(5)
    raise TimeoutError("External LLM timed out after blocking the worker")
