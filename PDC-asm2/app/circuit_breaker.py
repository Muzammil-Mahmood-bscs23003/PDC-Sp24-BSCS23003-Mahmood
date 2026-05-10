from __future__ import annotations

import inspect
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Awaitable, Callable, Optional, TypeVar


T = TypeVar("T")


class BreakerState(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreakerOpenError(RuntimeError):
    pass


@dataclass
class CircuitBreaker:
    failure_threshold: int = 3
    recovery_timeout_seconds: float = 10.0
    _state: BreakerState = BreakerState.CLOSED
    _failure_count: int = 0
    _last_failure_time: float = 0.0
    _clock: Callable[[], float] = time.monotonic

    def state(self) -> BreakerState:
        self._refresh_state()
        return self._state

    def _refresh_state(self) -> None:
        if self._state == BreakerState.OPEN and self._clock() - self._last_failure_time >= self.recovery_timeout_seconds:
            self._state = BreakerState.HALF_OPEN

    def _record_success(self) -> None:
        self._state = BreakerState.CLOSED
        self._failure_count = 0
        self._last_failure_time = 0.0

    def _record_failure(self) -> None:
        self._failure_count += 1
        self._last_failure_time = self._clock()
        if self._failure_count >= self.failure_threshold:
            self._state = BreakerState.OPEN
        else:
            self._state = BreakerState.CLOSED

    async def call(
        self,
        operation: Callable[..., T | Awaitable[T]],
        *args: Any,
        fallback: Optional[Callable[[], T]] = None,
        **kwargs: Any,
    ) -> T:
        self._refresh_state()
        if self._state == BreakerState.OPEN:
            if fallback is not None:
                fallback_result = fallback()
                if inspect.isawaitable(fallback_result):
                    return await fallback_result
                return fallback_result
            raise CircuitBreakerOpenError("Circuit breaker is open")

        try:
            result = operation(*args, **kwargs)
            if inspect.isawaitable(result):
                result = await result
        except Exception:
            self._record_failure()
            if fallback is not None:
                fallback_result = fallback()
                if inspect.isawaitable(fallback_result):
                    return await fallback_result
                return fallback_result
            raise

        self._record_success()
        return result
