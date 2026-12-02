"""Самопроверка MCP-сервера doi2bib: python check_hw3.py (из корня проекта).

По умолчанию сеть не нужна: проверяются форма инструмента, `--selftest` и MCP-сессия
с заведомо неверным DOI. Флаг `--online` добавляет живой запрос к doi2bib.org.
Код 0 — проверка пройдена, код 1 — есть замечания.
"""
from __future__ import annotations

import ast
import asyncio
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOL = ROOT / "tool" / "doi2bib_mcp.py"
TOOL_NAME = "doi_to_bibtex"

try:
    from mcp import Client, StdioServerParameters
except ImportError:
    print(
        "нужен пакет mcp>=2.3.0: .venv/bin/python -m pip show mcp; "
        "сервер использует from mcp.server import MCPServer",
        file=sys.stderr,
    )
    sys.exit(1)

problems: list[str] = []
passed: list[str] = []


def check(ok: bool, text: str) -> None:
    (passed if ok else problems).append(text)


def tool_function(tree: ast.Module) -> ast.FunctionDef | None:
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and any(
            "tool" in ast.unparse(d) for d in node.decorator_list
        ):
            return node
    return None


def first_text(result) -> str:
    for block in result.content:
        if getattr(block, "type", None) == "text":
            return block.text
    return ""


def static_checks() -> None:
    check(TOOL.is_file(), "есть файл tool/doi2bib_mcp.py")
    if not TOOL.is_file():
        return

    source = TOOL.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        check(False, f"tool/doi2bib_mcp.py: AST разбирается ({exc})")
        return
    check(True, "tool/doi2bib_mcp.py: AST разбирается")

    function = tool_function(tree)
    check(function is not None, "tool/doi2bib_mcp.py: есть функция с декоратором tool")
    if function is None:
        return

    args = [a for a in function.args.args if a.arg != "self"]
    annotated = all(a.annotation is not None for a in args) and function.returns is not None
    check(
        annotated,
        f"tool/doi2bib_mcp.py: у инструмента {function.name} типы аргументов и результата",
    )

    doc = ast.get_docstring(function) or ""
    words = len(doc.split())
    check(
        words >= 12,
        f"tool/doi2bib_mcp.py: у инструмента {function.name} строка документации "
        f"(не короче 12 слов; слов: {words})",
    )
    check(
        "DOI" in doc and "BibTeX" in doc and "Вызывать" in doc,
        "tool/doi2bib_mcp.py: документация называет DOI, BibTeX и когда вызывать",
    )

    run = subprocess.run(
        [sys.executable, str(TOOL), "--selftest"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    detail = (run.stdout or run.stderr).strip().splitlines()
    check(
        run.returncode == 0,
        "tool/doi2bib_mcp.py: --selftest завершается с кодом 0"
        + (f" ({detail[0]})" if detail else ""),
    )


async def mcp_checks(online: bool) -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(TOOL)],
        cwd=str(ROOT),
    )
    try:
        async with Client(params, mode="legacy", read_timeout_seconds=30) as client:
            info = client.server_info
            check(
                bool(info) and info.name == "doi2bib",
                "MCP: server_info.name == doi2bib",
            )

            tools = await client.list_tools()
            names = [t.name for t in tools.tools]
            check(TOOL_NAME in names, f"MCP: инструмент {TOOL_NAME} в list_tools")
            tool = next((t for t in tools.tools if t.name == TOOL_NAME), None)
            properties = (tool.input_schema or {}).get("properties", {}) if tool else {}
            check(
                "doi" in properties and "timeout" in properties,
                "MCP: input_schema содержит аргументы doi и timeout",
            )

            bad = await client.call_tool(TOOL_NAME, {"doi": "not-a-doi"})
            check(bad.is_error, "MCP: not-a-doi возвращает is_error=true")
            check(
                "DOI" in first_text(bad),
                "MCP: ошибка not-a-doi содержит понятное сообщение о DOI",
            )

            if online:
                result = await client.call_tool(
                    TOOL_NAME,
                    {"doi": "10.1029/2012JA017753", "timeout": 20.0},
                )
                text = first_text(result)
                check(
                    not result.is_error,
                    "MCP --online: запрос 10.1029/2012JA017753 без ошибки",
                )
                check(
                    text.startswith("@") and ("Shimeis" in text or "2012JA017753" in text),
                    "MCP --online: ответ — BibTeX статьи Shimeis 2012",
                )
                if text:
                    print("\nBibTeX:\n" + text + "\n")
    except Exception as exc:
        check(False, f"MCP: сессия mcp.Client завершилась ({type(exc).__name__}: {exc})")


def main() -> int:
    online = "--online" in sys.argv
    static_checks()
    try:
        asyncio.run(mcp_checks(online))
    except Exception as exc:
        check(False, f"MCP: проверка не запустилась ({type(exc).__name__}: {exc})")

    for text in passed:
        print("  да  ", text)
    for text in problems:
        print("  НЕТ ", text)
    print(f"\nпройдено {len(passed)} из {len(passed) + len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
