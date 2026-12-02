# ДЗ 3. Инструменты и масштаб — отчёт

Отчёт только о созданном MCP-сервере; сценарий и метка `hw3` в задачу не входили.
Репозиторий: ссылка не задавалась, метка `hw3` не создавалась.
Проект: исследование связи GEC ионосферы с площадью областей, похожих на корональные дыры.

## 1. Потребность и инструмент

Агенту не хватало готовой BibTeX-записи: при работе с заметками источников и списком
литературы DOI известен, а поля записи приходилось бы собирать вручную. Инструмент
закрывает эту потребность одним вызовом к doi2bib.org.

Файл: `tool/doi2bib_mcp.py`. Инструмент: `doi_to_bibtex`, аргументы `doi: str` и
`timeout: float = 15.0`, возвращает `str`. Строка документации из кода дословно:

```
Вернуть BibTeX-запись для DOI через doi2bib.org.

Вызывать, когда нужна готовая BibTeX-строка для списка литературы, заметки
источника или отчёта, а DOI известен. doi — DOI в виде 10.<префикс>/<суффикс>;
допускаются префиксы doi:, https://doi.org/ и http://dx.doi.org/.
timeout — таймаут HTTP-запроса в секундах, по умолчанию 15.
Возвращает текст BibTeX (начинается с @article{...}) без изменений; при
неверном DOI или ошибке сети выбрасывает исключение с понятным сообщением.
```

Команда проверки без агента и её фактический вывод:

```
$ .venv/bin/python tool/doi2bib_mcp.py --selftest
doi_to_bibtex: проверки пройдены; нормализация, URL и разбор BibTeX работают без сети
```

`[порождено]` код сервера написан моделью; проверен `--selftest` (нормализация DOI,
сборка URL, разбор BibTeX и отказ на HTML/пустой ответ) и корневым `check_hw3.py`.
`[источник]` адрес endpoint взят из JS-бандла doi2bib.org:
`https://www.doi2bib.org/8350e5a3e24c153df2275c9f80692773/doi2bib?id=<DOI>`.

## 2. Вызов по описанию

Запрос пользователя (без имени инструмента):

```
Добавить в проект MCP-сервер на Python, который по DOI возвращает строку BibTeX,
используя https://www.doi2bib.org/.
```

Строка вызова из MCP-сессии и ответ:

```
▸ doi_to_bibtex doi2bib_mcp
@article{Shimeis_2012, title={Signature of the coronal hole near the north crest equatorial anomaly over Egypt during the strong geomagnetic storm 5 April 2010}, volume={117}, ISSN={0148-0227}, url={http://dx.doi.org/10.1029/2012JA017753}, DOI={10.1029/2012ja017753}, number={A7}, journal={Journal of Geophysical Research: Space Physics}, publisher={American Geophysical Union (AGU)}, author={Shimeis, A. and Fathy, I. and Amory‐Mazaudier, C. and Fleury, R. and Mahrous, A. M. and Yumoto, K. and Groves, K.}, year={2012}, month=July }
```

Честно: сеанса с подключённым учебным агентом не было — `ai4science` в проекте
недоступен. Вызов проверен официальным `mcp.Client` из `check_hw3.py`: клиент
запускает `tool/doi2bib_mcp.py` как подпроцесс, получает `list_tools` и вызывает
`doi_to_bibtex`. В строке документации явно добавлены «когда вызывать» и «что
возвращает», чтобы модель выбирала инструмент без подсказки имени.

## 3. Сценарий

Не применимо: сценарий из двух ролей не входил в задачу.

## 4. Обрыв связи и журнал

Не применимо: tmux и обрыв связи не входили в задачу.

## 5. Воспроизведение

Окружение: Python 3.12.13 из `.venv`, пакет `mcp 2.3.0`. Команды выполнялись
интерпретатором `.venv/bin/python`, потому что `python`/`python3` в оболочке агента
на PATH отсутствуют.

```
.venv/bin/python tool/doi2bib_mcp.py --selftest
.venv/bin/python check_hw3.py
.venv/bin/python check_hw3.py --online
.venv/bin/python -m pytest tests -q
```

Фактический вывод `.venv/bin/python check_hw3.py`:

```
  да   есть файл tool/doi2bib_mcp.py
  да   tool/doi2bib_mcp.py: AST разбирается
  да   tool/doi2bib_mcp.py: есть функция с декоратором tool
  да   tool/doi2bib_mcp.py: у инструмента doi_to_bibtex типы аргументов и результата
  да   tool/doi2bib_mcp.py: у инструмента doi_to_bibtex строка документации (не короче 12 слов; слов: 61)
  да   tool/doi2bib_mcp.py: документация называет DOI, BibTeX и когда вызывать
  да   tool/doi2bib_mcp.py: --selftest завершается с кодом 0 (doi_to_bibtex: проверки пройдены; нормализация, URL и разбор BibTeX работают без сети)
  да   MCP: server_info.name == doi2bib
  да   MCP: инструмент doi_to_bibtex в list_tools
  да   MCP: input_schema содержит аргументы doi и timeout
  да   MCP: not-a-doi возвращает is_error=true
  да   MCP: ошибка not-a-doi содержит понятное сообщение о DOI

пройдено 12 из 12
```

`.venv/bin/python check_hw3.py --online` → `пройдено 14 из 14`, код 0, BibTeX
`@article{Shimeis_2012, ...}`. `.venv/bin/python -m pytest tests -q` → `45 passed`,
код 0 (тесты HW2 не сломались). Метка `hw3` не создавалась, коммит не делался.

## 6. Что не получилось

- В `mcp 2.x` модуль `mcp.server.fastmcp` удалён намеренно и падает при импорте,
  поэтому сервер использует `from mcp.server import MCPServer`.
- Обычный `ValueError` из инструмента mcp 2.3.0 отдаёт клиенту общий текст
  `Error executing tool ...`; чтобы сообщение об ошибке было понятным, инструмент
  переводит `ValueError` в `ToolError`.
- Реальное подключение к учебному агенту не проверялось: `ai4science` недоступен,
  проверка шла официальным `mcp.Client`.
- Endpoint doi2bib.org недокументирован (opaque hash в пути) и может измениться;
  живой запрос требует сети, поэтому по умолчанию `check_hw3.py` работает без неё.
- Ссылка на репозиторий и метка `hw3` не задавались.

## 7. Использование ИИ-ассистентов

| Фрагмент | Пометка | Инструмент или модель | Чем проверено |
|---|---|---|---|
| код сервера `tool/doi2bib_mcp.py` | `[порождено]` | ИИ-ассистент Kilo | `--selftest` и `check_hw3.py` |
| код проверки `check_hw3.py` | `[порождено]` | ИИ-ассистент Kilo | `check_hw3.py` без сети и `--online` |
| текст отчёта | `[порождено]` | ИИ-ассистент Kilo | сверка с фактическим выводом команд |
| постановка задачи | `[написано]` | — | — |
| endpoint doi2bib.org | `[источник]` | JS-бандл doi2bib.org | HTTP-ответ `@article{Shimeis_2012, ...}` |
