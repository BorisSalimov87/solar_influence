"""doi2bib_mcp — MCP-сервер: DOI → BibTeX через doi2bib.org.

Один инструмент `doi_to_bibtex` закрывает потребность проекта в готовой BibTeX-записи
для заметок источников и списков литературы: DOI известен, а запись нужно получить
без ручного копирования полей.

Подключение к агенту: запускать `python tool/doi2bib_mcp.py` без аргументов — сервер
общается по stdio (JSON-RPC), поэтому stdout занят протоколом.

Проверка без агента:  python tool/doi2bib_mcp.py --selftest
Вызов из командной строки: python tool/doi2bib_mcp.py --doi 10.1029/2012JA017753
"""
from __future__ import annotations

import re
import sys
import urllib.error
import urllib.parse
import urllib.request

try:
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:  # без пакета mcp сервер запустить нельзя
    sys.exit(
        "нужен пакет mcp>=2.3.0: "
        "from mcp.server import MCPServer; подробности: pyproject.toml"
    )

SERVER_NAME = "doi2bib"
TOOL_NAME = "doi_to_bibtex"
ENDPOINT = "https://www.doi2bib.org/8350e5a3e24c153df2275c9f80692773/doi2bib"
USER_AGENT = "doi2bib-mcp/1.0"
DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$")
DOI_PREFIXES = (
    "https://dx.doi.org/",
    "http://dx.doi.org/",
    "https://doi.org/",
    "http://doi.org/",
    "https://www.doi.org/",
    "doi:",
)

mcp = MCPServer(SERVER_NAME, version="1.0.0")


def normalize_doi(raw: str) -> str:
    """Убрать префиксы и пробелы, проверить форму DOI и вернуть каноническую запись."""
    if not isinstance(raw, str):
        raise ValueError("DOI должен быть строкой")
    doi = raw.strip()
    if not doi:
        raise ValueError("пустой DOI")
    lowered = doi.lower()
    for prefix in DOI_PREFIXES:
        if lowered.startswith(prefix):
            doi = doi[len(prefix):].strip()
            break
    if not DOI_PATTERN.fullmatch(doi):
        raise ValueError(
            f"неверный DOI: {raw!r}; ожидается 10.<префикс>/<суффикс>"
        )
    return doi


def build_url(doi: str) -> str:
    """Собрать адрес doi2bib.org; DOI кодируется целиком, включая косую черту."""
    return f"{ENDPOINT}?id={urllib.parse.quote(doi, safe='')}"


def parse_bibtex(text: str) -> str:
    """Проверить, что ответ начинается с @<тип>{, и вернуть его без краевых пробелов."""
    value = text.strip()
    if not value:
        raise ValueError("doi2bib.org вернул пустой ответ")
    if not re.match(r"^@[A-Za-z]+\{", value):
        preview = " ".join(value.split())[:80]
        raise ValueError(f"doi2bib.org вернул не BibTeX: {preview!r}")
    return value


def fetch_bibtex(doi: str, timeout: float = 15.0) -> str:
    """Запросить doi2bib.org и вернуть BibTeX; ошибки — ValueError с понятным текстом."""
    if not 0 < timeout <= 60:
        raise ValueError("timeout должен быть больше 0 и не больше 60 секунд")
    normalized = normalize_doi(doi)
    request = urllib.request.Request(
        build_url(normalized),
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/plain, application/x-bibtex",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            body = response.read().decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        if exc.code == 400:
            raise ValueError(f"DOI не распознан doi2bib.org: {normalized}") from exc
        if exc.code == 404:
            raise ValueError(f"запись не найдена для DOI: {normalized}") from exc
        raise ValueError(
            f"doi2bib.org ответил HTTP {exc.code} для DOI {normalized}"
        ) from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        reason = getattr(exc, "reason", exc)
        raise ValueError(f"doi2bib.org недоступен: {reason}") from exc
    return parse_bibtex(body)


@mcp.tool()
def doi_to_bibtex(doi: str, timeout: float = 15.0) -> str:
    """Вернуть BibTeX-запись для DOI через doi2bib.org.

    Вызывать, когда нужна готовая BibTeX-строка для списка литературы, заметки
    источника или отчёта, а DOI известен. doi — DOI в виде 10.<префикс>/<суффикс>;
    допускаются префиксы doi:, https://doi.org/ и http://dx.doi.org/.
    timeout — таймаут HTTP-запроса в секундах, по умолчанию 15.
    Возвращает текст BibTeX (начинается с @article{...}) без изменений; при
    неверном DOI или ошибке сети выбрасывает исключение с понятным сообщением.
    """
    try:
        return fetch_bibtex(doi, timeout)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc


def selftest() -> None:
    """Проверить нормализацию, сборку URL и разбор BibTeX без обращения к сети."""
    assert normalize_doi("  10.1029/2012JA017753  ") == "10.1029/2012JA017753"
    assert normalize_doi("doi:10.1029/2012JA017753") == "10.1029/2012JA017753"
    assert normalize_doi("https://doi.org/10.1029/2012JA017753") == "10.1029/2012JA017753"
    assert normalize_doi("http://dx.doi.org/10.1029/2012JA017753") == "10.1029/2012JA017753"

    for bad in ("not-a-doi", "10.1002", "", "   ", "doi:10.123/foo bar"):
        try:
            normalize_doi(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"ожидался отказ для DOI {bad!r}")

    url = build_url("10.1029/2012JA017753")
    assert "%2F" in url and "id=10.1029%2F2012JA017753" in url, url

    fixture = " @article{Shimeis_2012, title={Signature}, DOI={10.1029/2012ja017753}} "
    parsed = parse_bibtex(fixture)
    assert parsed.startswith("@article{") and parsed.endswith("}"), parsed

    for bad_text in ("", "   ", "<!doctype html>", "Not found"):
        try:
            parse_bibtex(bad_text)
        except ValueError:
            pass
        else:
            raise AssertionError(f"ожидался отказ для ответа {bad_text!r}")

    print(
        "doi_to_bibtex: проверки пройдены; "
        "нормализация, URL и разбор BibTeX работают без сети"
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if "--selftest" in args:
        try:
            selftest()
        except Exception as exc:  # самопроверка сообщает об ошибке кодом 1
            print(f"ошибка самопроверки: {exc}", file=sys.stderr)
            return 1
        return 0
    if "--doi" in args:
        position = args.index("--doi")
        if position + 1 >= len(args):
            print(
                "использование: python tool/doi2bib_mcp.py --doi <DOI>",
                file=sys.stderr,
            )
            return 2
        try:
            print(doi_to_bibtex(args[position + 1]))
        except Exception as exc:
            print(f"ошибка: {exc}", file=sys.stderr)
            return 2
        return 0
    mcp.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
