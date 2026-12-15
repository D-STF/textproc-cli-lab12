"""Модульные тесты для фабрик преобразователей (src/textproc/factories)."""

import pytest
from textproc.factories import (
    create_pipeline,
    create_prefix_adder,
    create_replacer,
    create_word_filter,
)


@pytest.fixture
def sample_multiline_text() -> str:
    """Фикстура с многострочным текстом для проверки фабрик."""
    return "Python это мощный язык\nТут есть короткие слова\nPython и код"


def test_replacer_replaces_all_occurrences(sample_multiline_text: str) -> None:
    """Базовая проверка: заменяются все вхождения подстроки."""
    replacer = create_replacer("Python", "Rust")
    result = replacer(sample_multiline_text)
    assert "Python" not in result
    assert result.count("Rust") == 2


def test_prefix_adder_adds_prefix_to_each_line(sample_multiline_text: str) -> None:
    """Базовая проверка: префикс добавляется к каждой строке."""
    adder = create_prefix_adder(">> ")
    result = adder(sample_multiline_text)
    lines = result.splitlines()
    assert len(lines) == 3
    assert all(line.startswith(">> ") for line in lines)


def test_prefix_adder_preserves_trailing_newline() -> None:
    """Сохранение завершающего переноса строки."""
    adder = create_prefix_adder("- ")
    assert adder("строка 1\nстрока 2\n") == "- строка 1\n- строка 2\n"


@pytest.mark.parametrize(
    "min_len, expected",
    [
        (2, "Я ем суп утром"),
        (3, "суп утром"),
        (5, "утром"),
        (10, ""),
    ],
)
def test_word_filter_parametrized(min_len: int, expected: str) -> None:
    """Параметризованный тест фильтра длины слов (включая граничное равенство ==)."""
    word_filter = create_word_filter(min_len)
    assert word_filter("Я ем суп утром") == expected


def test_word_filter_preserves_trailing_newline() -> None:
    """Фильтр слов сохраняет завершающий перенос строки."""
    word_filter = create_word_filter(4)
    assert word_filter("кот собака\n") == "собака\n"


def test_factories_are_independent() -> None:
    """Независимость замыканий: две фабрики с разными параметрами не мешают друг другу."""
    r1 = create_replacer("a", "b")
    r2 = create_replacer("x", "y")
    assert r1("ax") == "bx"
    assert r2("ax") == "ay"


def test_pipeline_applies_functions_in_order() -> None:
    """Конвейер create_pipeline применяет преобразователи строго слева направо."""
    pipeline = create_pipeline([
        create_replacer("мир", "Python"),
        create_prefix_adder("[OK] "),
    ])
    assert pipeline("Привет мир") == "[OK] Привет Python"
