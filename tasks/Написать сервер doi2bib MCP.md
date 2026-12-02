---
type: Задача
status: выполнена
---
# Написать сервер doi2bib MCP

Готово, когда: `tool/doi2bib_mcp.py` импортирует `mcp.server.MCPServer`, объявляет инструмент `doi_to_bibtex(doi: str, timeout: float = 15.0) -> str` с docstring, нормализует DOI, ходит на doi2bib.org, разбирает BibTeX и отдаёт понятные ошибки; `python tool/doi2bib_mcp.py --selftest` даёт код 0 без сети; `--doi` печатает BibTeX; без аргументов запускается stdio-сервер.
Не входит: `check_hw3.py`, отчёт, сетевые проверки в `--selftest`.

## Итог
Создан `tool/doi2bib_mcp.py`: `MCPServer("doi2bib", version="1.0.0")`, инструмент `doi_to_bibtex(doi: str, timeout: float = 15.0) -> str`, функции `normalize_doi`, `build_url`, `parse_bibtex`, `fetch_bibtex`, режимы `--selftest`/`--doi`, stdio по умолчанию. Проверка: `python tool/doi2bib_mcp.py --selftest` → код 0, `doi_to_bibtex: проверки пройдены; ...`; `--doi 10.1029/2012JA017753` → `@article{Shimeis_2012, ...}`, код 0.

## Связи
- тип: [[Задача]]
- подзадачаОт: [[Сделать MCP-сервер doi2bib]]
