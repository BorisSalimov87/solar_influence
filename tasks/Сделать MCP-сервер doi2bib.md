---
type: Задача
status: выполнена
---
# Сделать MCP-сервер doi2bib

Запрос пользователя: «Plan file: .kilo/plans/1796230040099-doi2bib-mcp-plan.md
Read this file first and treat it as the source of truth for implementation.»

Готово, когда: есть `tool/doi2bib_mcp.py` с инструментом `doi_to_bibtex`, `python tool/doi2bib_mcp.py --selftest` даёт код 0, `python check_hw3.py` печатает все `да` и `пройдено N из N` с кодом 0, `python check_hw3.py --online` получает BibTeX `@article{Shimeis_2012, ...}`, есть `REPORT_hw3.md` по разделам 1, 2, 5, 6, 7 шаблона, а `INDEX.md`, `STATUS.md`, `diary.md` обновлены.
Не входит: сценарий двух ролей, `bus/`, `scenario/`, tmux и обрыв связи, `git tag hw3`, коммит, `REPORT.md`, `pyproject.toml`, `uv.lock`, данные, `checks/`, `ontology.yaml`.

## План
- Написать сервер doi2bib MCP
- Написать проверку check_hw3
- Написать отчёт REPORT_hw3 и летопись

## Итог
Все 3 подзадачи выполнены. Созданы `tool/doi2bib_mcp.py` (MCP-сервер `doi_to_bibtex`), `check_hw3.py` (без сети `12 из 12`, `--online` `14 из 14`) и `REPORT_hw3.md`; `INDEX.md`, `STATUS.md`, `diary.md` обновлены. Существующие тесты HW2 не сломаны: `.venv/bin/python -m pytest tests -q` → `45 passed`, код 0. Данные, `checks/`, `src/`, `ontology.yaml`, `pyproject.toml`, `uv.lock` и `REPORT.md` не изменялись; коммит и метка `hw3` не создавались.

## Связи
- тип: [[Задача]]
