# -*- coding: utf-8 -*-
"""Исправленный скрипт для отладки (ЛР 11, Этап 2).

Вариант: Closure_1 — «Система обработки текстовых данных».
Все 7 багов найдены через отладчик (breakpoints) и исправлены.
"""

import functools
from typing import Callable, List, Optional

TextTransformer = Callable[[str], str]


# ============================================================
# ЗАДАНИЕ 1. Фабрика преобразователей текста (Замыкания)
# ============================================================

def create_replacer(old: str, new: str) -> TextTransformer:
    """Возвращает функцию, заменяющую все вхождения old на new в тексте."""
    def replacer(text: str) -> str:
        # ИСПРАВЛЕН БАГ 1: убран лишний третий аргумент count=1
        return text.replace(old, new)
    replacer.__name__ = f"replacer('{old}' -> '{new}')"
    return replacer


def create_prefix_adder(prefix: str) -> TextTransformer:
    """Возвращает функцию, добавляющую prefix в начало каждой строки текста."""
    def prefix_adder(text: str) -> str:
        # ИСПРАВЛЕН БАГ 2: splitlines() вместо split(), чтобы делить по строкам, а не по словам
        lines = text.splitlines()
        return '\n'.join(prefix + line for line in lines)
    prefix_adder.__name__ = f"prefix_adder('{prefix}')"
    return prefix_adder


def create_word_filter(min_length: int) -> TextTransformer:
    """Возвращает функцию, удаляющую из текста все слова короче min_length."""
    def word_filter(text: str) -> str:
        words = text.split()
        # ИСПРАВЛЕН БАГ 3: нестрогое сравнение >= вместо >
        filtered = [word for word in words if len(word) >= min_length]
        return ' '.join(filtered)
    word_filter.__name__ = f"word_filter(>={min_length})"
    return word_filter


def create_pipeline(funcs: List[TextTransformer]) -> TextTransformer:
    """Возвращает функцию, применяющую список преобразователей последовательно."""
    def pipeline(text: str) -> str:
        result = text
        # ИСПРАВЛЕН БАГ 4: убран reversed(), функции применяются слева направо
        for f in funcs:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


# ============================================================
# ЗАДАНИЕ 2. Декораторы для текстовых функций
# ============================================================

def log_calls(func: Callable) -> Callable:
    """Декоратор, логирующий вызовы функции: имя, аргументы, результат."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор, считающий количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator


# ============================================================
# ЗАДАНИЕ 3. Класс-анализатор текста
# ============================================================

class TextAnalyzer:
    """Класс-анализатор, хранящий текст и применяющий к нему преобразователи."""

    # ИСПРАВЛЕН БАГ 5: None по умолчанию вместо мутабельного списка []
    def __init__(self, text: str, history: Optional[List[str]] = None):
        self._data = text
        self._history = list(history) if history is not None else []

    def __call__(self, transformer: Callable) -> None:
        """Применяет преобразователь к тексту, мутирует объект, обновляет историю."""
        self._data = transformer(self._data)
        name = getattr(transformer, '__name__', str(transformer))
        self._history.append(name)

    def __len__(self) -> int:
        """Возвращает длину текущего текста."""
        return len(self._data)

    def __str__(self) -> str:
        """Красивое представление: первые 50 символов текста."""
        # ИСПРАВЛЕН БАГ 6: возвращаем срез текста вместо адреса в памяти
        return self._data[:50]

    def history(self) -> List[str]:
        """Возвращает список имён применённых преобразователей."""
        return list(self._history)


# ============================================================
# ЗАДАНИЕ 4. Класс-конвейер обработки текста
# ============================================================

class TextProcessor:
    """Класс-конвейер, применяющий список преобразователей к тексту."""

    def __init__(self, transformers: List[TextTransformer]):
        self._transformers = list(transformers)

    def process(self, text: str) -> str:
        """Применяет все преобразователи последовательно с логированием."""
        current = text
        for t in self._transformers:
            name = getattr(t, '__name__', str(t))
            current = t(current)
            print(f"[{name}] длина результата: {len(current)}")
        print(f"[FINAL] Итоговая длина: {len(current)} символов")
        # ИСПРАВЛЕН БАГ 7: добавлен возврат итоговой строки
        return current

    def __len__(self) -> int:
        """Возвращает количество преобразователей в конвейере."""
        return len(self._transformers)

    def __iter__(self):
        """Итерация по преобразователям."""
        return iter(self._transformers)


# ============================================================
# Тестовые данные
# ============================================================

SAMPLE_TEXT = """Python это мощный язык программирования
Он используется для анализа данных и машинного обучения
Студенты ПГНИУ изучают Python на первом курсе"""


# ============================================================
# ДЕМОНСТРАЦИЯ: Проверка работы (все тесты проходят корректно)
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Тестирование исправленного скрипта (Closure_1)")
    print("=" * 60)

    # Тест 1: Замена всех вхождений
    print("\n--- Тест 1: Замена всех вхождений ---")
    replacer = create_replacer("Python", "JAVA")
    result = replacer(SAMPLE_TEXT)
    print(f"Вхождений 'JAVA' в результате: {result.count('JAVA')}")
    print(f"Ожидаем: 2, Получили: {result.count('JAVA')}")

    # Тест 2: Префикс к каждой СТРОКЕ
    print("\n--- Тест 2: Префикс к каждой строке ---")
    prefix_adder = create_prefix_adder(">> ")
    result = prefix_adder(SAMPLE_TEXT)
    prefix_count = result.count(">> ")
    print("Строк в тексте: 3")
    print(f"Префиксов в результате: {prefix_count}")
    print(f"Ожидаем: 3 префикса, Получили: {prefix_count}")

    # Тест 3: Фильтр слов (удалить слова короче 5 символов)
    print("\n--- Тест 3: Фильтр слов (мин. длина 5) ---")
    word_filter = create_word_filter(5)
    test_text = "Я ел кашу утром сегодня"
    result = word_filter(test_text)
    print(f"Исходный текст: '{test_text}'")
    print(f"Результат:      '{result}'")
    print(f"Слово 'утром' (5 букв) должно остаться: {'утром' in result}")
    print("Ожидаем: True")

    # Тест 4: Порядок применения конвейера
    print("\n--- Тест 4: Порядок конвейера ---")
    pipeline = create_pipeline([
        create_replacer("Python", "JAVA"),
        create_prefix_adder("[OK] "),
    ])
    result = pipeline("Python язык")
    print(f"Результат: '{result}'")
    print("Ожидаем: '[OK] JAVA язык' (сначала замена, потом префикс)")

    # Тест 5: Мутабельный аргумент по умолчанию
    print("\n--- Тест 5: Независимость объектов ---")
    analyzer1 = TextAnalyzer("Первый текст")
    analyzer2 = TextAnalyzer("Второй текст")
    analyzer1(create_replacer("Первый", "ИЗМЕНЁННЫЙ"))
    print(f"История analyzer1: {analyzer1.history()}")
    print(f"История analyzer2: {analyzer2.history()}")
    print("Ожидаем: история analyzer2 должна быть ПУСТОЙ []")

    # Тест 6: Красивое представление __str__
    print("\n--- Тест 6: __str__ ---")
    analyzer = TextAnalyzer(SAMPLE_TEXT)
    print(f"str(analyzer): {analyzer}")
    print("Ожидаем: первые 50 символов текста, а не адрес в памяти")

    # Тест 7: Конвейер возвращает результат
    print("\n--- Тест 7: Конвейер возвращает результат ---")
    processor = TextProcessor([create_word_filter(3)])
    result = processor.process(SAMPLE_TEXT)
    print(f"Результат конвейера: {result}")
    print(f"Ожидаем: строку, Получили: {type(result).__name__}")

    print("\n" + "=" * 60)
    print("Тестирование завершено. Все 7 багов исправлены!")
    print("=" * 60)
