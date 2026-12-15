"""Модульные тесты для класса TextAnalyzer (src/textproc/analyzers)."""

import pytest
from textproc.analyzers import TextAnalyzer
from textproc.factories import create_replacer, create_word_filter


@pytest.fixture
def analyzer_with_text() -> TextAnalyzer:
    """Фикстура: свежий экземпляр TextAnalyzer для каждого теста."""
    return TextAnalyzer("Привет мир программирования на Python")


def test_analyzer_len_returns_text_length(analyzer_with_text: TextAnalyzer) -> None:
    """__len__ возвращает точную длину текущего текста."""
    assert len(analyzer_with_text) == len("Привет мир программирования на Python")


def test_analyzer_call_mutates_data_and_records_history(analyzer_with_text: TextAnalyzer) -> None:
    """__call__ применяет преобразователь, изменяет текст и записывает шаг в историю."""
    analyzer_with_text(create_replacer("Python", "Rust"))
    analyzer_with_text(create_word_filter(5))

    assert analyzer_with_text.data == "Привет программирования"
    assert len(analyzer_with_text.history()) == 2


def test_analyzer_str_returns_first_50_chars() -> None:
    """__str__ возвращает превью (первые 50 символов), а не адрес в памяти."""
    long_text = "А" * 80
    analyzer = TextAnalyzer(long_text)
    assert str(analyzer) == "А" * 50
    assert len(str(analyzer)) == 50


def test_analyzer_history_returns_copy(analyzer_with_text: TextAnalyzer) -> None:
    """history() возвращает копию списка, защищая внутреннее состояние от мутации."""
    analyzer_with_text(create_replacer("мир", "код"))
    external_history = analyzer_with_text.history()
    external_history.clear()

    assert len(analyzer_with_text.history()) == 1
