from __future__ import annotations

import asyncio
import unittest

from app.circuit_breaker import BreakerState, CircuitBreaker
from app.resilience import STUDENT_HEADER, STUDENT_ID, inject_student_header


class ResilienceTests(unittest.TestCase):
    def test_student_header_helper_sets_required_header(self) -> None:
        headers: dict[str, str] = {}

        inject_student_header(headers)

        self.assertEqual(headers[STUDENT_HEADER], STUDENT_ID)

    def test_circuit_breaker_opens_after_repeated_failures(self) -> None:
        breaker = CircuitBreaker(failure_threshold=3, recovery_timeout_seconds=60.0)
        call_count = 0

        async def failing_operation(prompt: str) -> str:
            nonlocal call_count
            call_count += 1
            raise TimeoutError("LLM timed out")

        async def run_three_failures() -> list[dict[str, str | bool]]:
            results = []
            for _ in range(4):
                result = await breaker.call(
                    failing_operation,
                    "Summarize chapter 1",
                    fallback=lambda: "Fallback response for: Summarize chapter 1",
                )
                results.append(
                    {
                        "response": result,
                        "fallback_used": result.startswith("Fallback response for:"),
                        "breaker_state": breaker.state().value,
                    }
                )
            return results

        results = asyncio.run(run_three_failures())

        self.assertEqual(call_count, 3)
        self.assertTrue(results[0]["fallback_used"])
        self.assertTrue(results[-1]["fallback_used"])
        self.assertEqual(results[-1]["breaker_state"], BreakerState.OPEN.value)


if __name__ == "__main__":
    unittest.main()