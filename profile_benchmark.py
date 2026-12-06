"""Скрипт профилирования проекта textproc-cli через cProfile и timeit (ЛР 11, Этап 3)."""

import cProfile
import logging
import pstats
import sys
import timeit
from io import StringIO
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from textproc import TextAnalyzer, TextProcessor
from textproc.factories import (
    create_pipeline,
    create_prefix_adder,
    create_replacer,
    create_word_filter,
)

# Отключаем вывод логов при бенчмарках, чтобы измерять чистую скорость алгоритмов
logging.getLogger("textproc").setLevel(logging.CRITICAL)

SAMPLE_TEXT = (
    "Python это мощный язык программирования для анализа данных и машинного обучения.\n"
    "Тут есть лишний сор, короткие предлоги и слова для фильтрации.\n"
    "Студенты изучают замыкания, декораторы и профилирование кода.\n"
) * 200  # 600 строк для наглядных замеров


def run_process_mode(text: str) -> str:
    transformers = [
        create_replacer("Python", "PYTHON_3"),
        create_word_filter(5),
        create_prefix_adder(">> "),
    ]
    processor = TextProcessor(transformers)
    return processor.process(text)


def run_analyze_mode(text: str) -> str:
    transformers = [
        create_replacer("Python", "PYTHON_3"),
        create_word_filter(5),
        create_prefix_adder(">> "),
    ]
    analyzer = TextAnalyzer(text)
    for step in transformers:
        analyzer(step)
    return analyzer.data


def run_stats_mode(text: str) -> dict:
    lines = text.splitlines()
    words = text.split()
    unique_words = {
        word.strip(".,!?:;\"'()").lower()
        for word in words
        if word.strip(".,!?:;\"'()")
    }
    avg_len = sum(len(w) for w in words) / len(words) if words else 0.0
    return {"lines": len(lines), "words": len(words), "unique": len(unique_words), "avg": avg_len}


if __name__ == "__main__":
    print("=== 1. Профилирование через cProfile (100 прогонов конвейера) ===")
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(100):
        run_process_mode(SAMPLE_TEXT)
    pr.disable()

    s = StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
    ps.print_stats(15)
    print(s.getvalue())

    print("=== 2. Сравнение режимов через timeit (по 200 прогонов) ===")
    t_process = timeit.timeit(lambda: run_process_mode(SAMPLE_TEXT), number=200)
    t_analyze = timeit.timeit(lambda: run_analyze_mode(SAMPLE_TEXT), number=200)
    t_stats = timeit.timeit(lambda: run_stats_mode(SAMPLE_TEXT), number=200)
    print(f"Режим process: {t_process:.4f} сек")
    print(f"Режим analyze: {t_analyze:.4f} сек")
    print(f"Режим stats:   {t_stats:.4f} сек")

    print("\n=== 3. Микробенчмарк отдельных фильтров через timeit (1000 вызовов) ===")
    f_replace = create_replacer("Python", "PYTHON_3")
    f_filter = create_word_filter(5)
    f_prefix = create_prefix_adder(">> ")
    f_pipe = create_pipeline([f_replace, f_filter, f_prefix])

    print(f"create_replacer:     {timeit.timeit(lambda: f_replace(SAMPLE_TEXT), number=1000):.4f} сек")
    print(f"create_word_filter:  {timeit.timeit(lambda: f_filter(SAMPLE_TEXT), number=1000):.4f} сек")
    print(f"create_prefix_adder: {timeit.timeit(lambda: f_prefix(SAMPLE_TEXT), number=1000):.4f} сек")
    print(f"create_pipeline:     {timeit.timeit(lambda: f_pipe(SAMPLE_TEXT), number=1000):.4f} сек")
