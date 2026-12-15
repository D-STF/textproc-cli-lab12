"""Тесты на граничные случаи, обработку исключений и настройку логирования."""

import logging
from pathlib import Path
import pytest
from main import load_data, save_data
from textproc.analyzers import TextAnalyzer
from textproc.factories import create_prefix_adder, create_replacer, create_word_filter
from textproc.logger import setup_logging
from textproc.pipeline import TextProcessor


def test_empty_input_string_does_not_crash() -> None:
    """Граничный случай 1: пустая строка корректно обрабатывается всеми фильтрами."""
    processor = TextProcessor([
        create_replacer("a", "b"),
        create_word_filter(3),
        create_prefix_adder(">> "),
    ])
    assert processor.process("") == ""


def test_all_words_filtered_out_returns_empty_string() -> None:
    """Граничный случай 2: ни один элемент не проходит фильтр -> пустой результат."""
    word_filter = create_word_filter(20)
    assert word_filter("короткие слова тут") == ""


def test_all_words_pass_filter_keeps_text_unchanged() -> None:
    """Граничный случай 3: все элементы проходят фильтр -> текст не меняется."""
    text = "программирование разработка"
    word_filter = create_word_filter(5)
    assert word_filter(text) == text


def test_load_data_nonexistent_file_raises_file_not_found(tmp_path: Path) -> None:
    """Исключение 1: несуществующий файл вызывает FileNotFoundError."""
    missing_file = tmp_path / "no_such_file.txt"
    with pytest.raises(FileNotFoundError):
        load_data(missing_file)


def test_load_data_directory_raises_is_a_directory_error(tmp_path: Path) -> None:
    """Исключение 2: передача папки вместо файла вызывает IsADirectoryError."""
    with pytest.raises(IsADirectoryError):
        load_data(tmp_path)


def test_save_and_load_roundtrip_with_tmp_path(tmp_path: Path) -> None:
    """Сохранение и чтение файла через временную директорию tmp_path."""
    target = tmp_path / "nested" / "result.txt"
    save_data(target, "Тестовый текст")
    assert load_data(target) == "Тестовый текст"


def test_setup_logging_creates_file_and_sets_levels(tmp_path: Path) -> None:
    """Проверка настройки логгера: режим verbose включает DEBUG на консоли."""
    log_file = tmp_path / "test.log"
    logger = setup_logging(log_file, verbose=True)
    logger.debug("Отладочное сообщение")
    logger.info("Информационное сообщение")

    for handler in list(logger.handlers):
        handler.close()
    logger.handlers.clear()

    content = log_file.read_text(encoding="utf-8")
    assert "[DEBUG] Отладочное сообщение" in content
    assert "[INFO] Информационное сообщение" in content
