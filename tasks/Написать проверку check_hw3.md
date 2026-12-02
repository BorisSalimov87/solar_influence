---
type: Задача
status: выполнена
---
# Написать проверку check_hw3

Готово, когда: корневой `check_hw3.py` статически проверяет файл и инструмент, запускает `--selftest`, открывает MCP-сессию официальным `mcp.Client` со `StdioServerParameters`, проверяет `server_info.name == "doi2bib"`, список инструментов и ошибку на `not-a-doi`; по умолчанию не требует сети; `--online` вызывает `10.1029/2012JA017753`; вывод `да`/`НЕТ`, `пройдено N из N`, код 1 при ошибке.
Не входит: `bus/`, `scenario/`, `journal.log`, `git tag hw3`, проверка `REPORT_hw3.md`.

## Итог
Создан корневой `check_hw3.py`: статические проверки AST, типов и docstring, запуск `--selftest`, MCP-сессия официального `mcp.Client` (`mode="legacy"`, `StdioServerParameters` со `sys.executable`), проверки `server_info.name == "doi2bib"`, `list_tools`, `is_error` на `not-a-doi` и `--online` для `10.1029/2012JA017753`. Проверка: `.venv/bin/python check_hw3.py` → `пройдено 12 из 12`, код 0; `.venv/bin/python check_hw3.py --online` → `пройдено 14 из 14`, код 0, BibTeX `@article{Shimeis_2012, ...}`; `.venv/bin/python -m pytest tests -q` → `45 passed`, код 0.

## Связи
- тип: [[Задача]]
- подзадачаОт: [[Сделать MCP-сервер doi2bib]]
