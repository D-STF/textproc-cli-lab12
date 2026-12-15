# Отчёт о покрытии кода тестами (Лабораторная работа № 12, Часть 5)

**Проект:** `textproc-cli` (вариант `Closure_1`)  
**Инструменты:** `pytest`, `coverage`  
**Итоговое покрытие пакета `src/textproc`:** **99%** (порог по заданию ≥ 70%)

---

## 1. Результаты `coverage report -m`

```text
Name                                       Stmts   Miss  Cover   Missing
------------------------------------------------------------------------
src\textproc\__init__.py                         5      0   100%
src\textproc\analyzers\__init__.py               2      0   100%
src\textproc\analyzers\analyzer.py              19      0   100%
src\textproc\decorators\__init__.py              2      0   100%
src\textproc\decorators\tools.py                36      1    97%   54
src\textproc\factories\__init__.py               2      0   100%
src\textproc\factories\transformers.py          39      0   100%
src\textproc\logger.py                          19      1    95%   12
src\textproc\pipeline\__init__.py                2      0   100%
src\textproc\pipeline\processor.py              17      0   100%
------------------------------------------------------------------------
TOTAL                                          143      2    99%
```

---

## 2. Анализ модулей с наименьшим покрытием

Почти все модули проекта (`factories`, `analyzers`, `pipeline` и пакетные `__init__.py`) покрыты на **100%**. Наименьшее покрытие зафиксировано в двух файлах:

1. **`src/textproc/logger.py` — 95% (не покрыта строка 12: `logger.handlers.clear()`):**
   * *Причина:* это защитная проверка при повторном вызове `setup_logging()` в рамках одного процесса. В тестовом сценарии `test_setup_logging_creates_file_and_sets_levels` логгер на момент запуска не имел активных обработчиков, поэтому условие `if logger.handlers:` не сработало.
2. **`src/textproc/decorators/tools.py` — 97% (не покрыта строка 54: `return None` в декораторе `@retry`):**
   * *Причина:* это недостижимый страховочный возврат (`fallback` для статического анализатора типов) после цикла повторных попыток, так как при `times >= 1` функция либо успешно возвращает значение внутри цикла, либо гарантированно выбрасывает `raise last_exception` строкой выше.
