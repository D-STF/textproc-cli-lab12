"""Модульные тесты для декораторов (src/textproc/decorators)."""

import logging
import pytest
from textproc.decorators import count_calls, log_calls, retry


def test_log_calls_logs_and_returns_result(caplog: pytest.LogCaptureFixture) -> None:
    """@log_calls пишет аргументы и результат в logger.debug и возвращает значение."""
    @log_calls
    def add(a: int, b: int) -> int:
        return a + b

    with caplog.at_level(logging.DEBUG, logger="textproc"):
        res = add(3, 4)

    assert res == 7
    assert "Вызов 'add'" in caplog.text
    assert "Результат 'add': 7" in caplog.text


def test_count_calls_increments_and_is_independent() -> None:
    """@count_calls считает вызовы и ведёт независимый счётчик для каждой функции."""
    @count_calls
    def fn_a(x: int) -> int:
        return x + 1

    @count_calls
    def fn_b(x: int) -> int:
        return x * 2

    fn_a(1)
    fn_a(2)
    fn_b(5)

    assert fn_a.call_count == 2
    assert fn_b.call_count == 1


def test_retry_succeeds_after_transient_failures() -> None:
    """@retry успешно завершается, если функция сработала со второй попытки."""
    attempts = 0

    @retry(times=3)
    def flaky() -> str:
        nonlocal attempts
        attempts += 1
        if attempts < 2:
            raise ValueError("Временный сбой")
        return "OK"

    assert flaky() == "OK"
    assert attempts == 2


def test_retry_raises_after_all_attempts_fail() -> None:
    """@retry пробрасывает исключение, если все попытки исчерпаны."""
    attempts = 0

    @retry(times=3)
    def always_fails() -> None:
        nonlocal attempts
        attempts += 1
        raise RuntimeError("Критическая ошибка")

    with pytest.raises(RuntimeError, match="Критическая ошибка"):
        always_fails()

    assert attempts == 3


def test_decorators_preserve_metadata_with_wraps() -> None:
    """functools.wraps сохраняет __name__ и __doc__ исходной функции."""
    @log_calls
    @count_calls
    def sample_func(x: int) -> int:
        """Документация тестовой функции."""
        return x

    assert sample_func.__name__ == "sample_func"
    assert sample_func.__doc__ == "Документация тестовой функции."
