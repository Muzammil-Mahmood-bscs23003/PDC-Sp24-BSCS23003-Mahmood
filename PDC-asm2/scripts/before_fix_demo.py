from __future__ import annotations

import time


class NaiveLLMClient:
    def generate(self, prompt: str) -> str:
        print("Naive path: calling external LLM synchronously...")
        time.sleep(5)
        raise TimeoutError("External LLM timed out after 5 seconds")


def naive_generate(prompt: str) -> None:
    client = NaiveLLMClient()
    print("Before fix demo starting")
    print(f"Prompt: {prompt}")
    try:
        response = client.generate(prompt)
        print(response)
    except TimeoutError as exc:
        print(f"Request failed and blocked the worker: {exc}")


if __name__ == "__main__":
    naive_generate("Summarize chapter 1")
