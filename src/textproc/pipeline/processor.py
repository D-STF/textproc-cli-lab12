"""Класс-конвейер для последовательной обработки текста."""

import logging
from typing import Callable, Iterable, Iterator, List

logger = logging.getLogger("textproc")


class TextProcessor:
    """Применяет список преобразователей к тексту с логированием шагов."""

    def __init__(self, transformers: Iterable[Callable[[str], str]]) -> None:
        self._transformers: List[Callable[[str], str]] = list(transformers)

    def process(self, text: str) -> str:
        """Применяет все преобразователи последовательно."""
        current = text
        for transformer in self._transformers:
            name = getattr(transformer, "__name__", "unknown")
            current = transformer(current)
            logger.debug(
                "Шаг конвейера [%s]. Промежуточный результат (%d симв.):\n%s",
                name,
                len(current),
                current,
            )
        return current

    def __len__(self) -> int:
        """Количество преобразователей в конвейере."""
        return len(self._transformers)

    def __iter__(self) -> Iterator[Callable[[str], str]]:
        """Итерация по самим функциям-преобразователям."""
        return iter(self._transformers)
