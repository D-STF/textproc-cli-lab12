"""Модульные тесты для класса TextProcessor (src/textproc/pipeline)."""

import pytest
from textproc.factories import create_prefix_adder, create_replacer, create_word_filter
from textproc.pipeline import TextProcessor


@pytest.fixture
def sample_processor() -> TextProcessor:
    """Фикстура: конвейер из трёх преобразователей."""
    return TextProcessor([
        create_replacer("старый", "новый"),
        create_word_filter(4),
        create_prefix_adder("> "),
    ])


def test_processor_process_applies_steps_sequentially(sample_processor: TextProcessor) -> None:
    """process() последовательно применяет все шаги и возвращает итоговую строку."""
    result = sample_processor.process("Это старый и длинный текст")
    assert result == "> новый длинный текст"


def test_processor_len_returns_transformer_count(sample_processor: TextProcessor) -> None:
    """__len__ возвращает количество преобразователей в конвейере."""
    assert len(sample_processor) == 3


def test_processor_iter_yields_all_transformers(sample_processor: TextProcessor) -> None:
    """__iter__ позволяет итерироваться по функциям конвейера."""
    steps = list(sample_processor)
    assert len(steps) == 3
    assert all(callable(step) for step in steps)
