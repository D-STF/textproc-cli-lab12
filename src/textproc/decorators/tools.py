"""Декораторы для логирования, подсчёта вызовов и повторных попыток."""

import functools
import logging
from typing import Any, Callable

logger = logging.getLogger("textproc")


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор, логирующий в logger.debug информацию о каждом вызове функции."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        kw_str = f" {kwargs}" if kwargs else ""
        logger.debug("Вызов '%s' с аргументами %s%s", func.__name__, args, kw_str)
        result = func(*args, **kwargs)
        logger.debug("Результат '%s': %s", func.__name__, result)
        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор, считающий количество вызовов декорированной функции."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Декоратор с параметром: повторяет вызов при исключении до times раз."""
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    last_exception = exc
                    logger.debug(
                        "Попытка %d/%d для '%s' завершилась ошибкой: %s",
                        attempt,
                        times,
                        func.__name__,
                        exc,
                    )
            if last_exception is not None:
                raise last_exception
            return None

        return wrapper

    return decorator
