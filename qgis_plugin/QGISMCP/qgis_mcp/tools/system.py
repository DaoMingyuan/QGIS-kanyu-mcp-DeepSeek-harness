from __future__ import annotations

import contextlib
import io
import math
import os
import re
import shlex
import stat
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsExpression,
    QgsFeature,
    QgsGeometry,
    QgsProject,
    QgsVectorLayer,
)

from ..harness_code_language import read_lang_hint_for_path

from .base import get_iface, register_tool


FETCH_URL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "fetch_url",
        "description": "获取指定 URL 的网页文本内容（支持 HTML 转纯文本）。",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "要获取的 URL"},
                "max_length": {"type": "integer", "description": "最大返回字符数，默认 8000"},
            },
            "required": ["url"],
        },
    },
}

WEB_SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "使用 DuckDuckGo 搜索网络并返回结果标题与链接列表。",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索关键词"},
                "num_results": {"type": "integer", "description": "结果数量，默认 5"},
            },
            "required": ["query"],
        },
    },
}

READ_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "读取本地文本文件内容（支持 txt/md/py/json/csv 等）。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文件绝对路径"},
                "offset": {"type": "integer", "description": "起始行号，从 1 开始，默认 1", "minimum": 1},
                "limit": {"type": "integer", "description": "最多返回行数，默认 2000，最大 2000", "minimum": 1, "maximum": 2000},
                "max_length": {"type": "integer", "description": "兼容的额外字符截断，未提供时不设旧默认上限", "minimum": 0},
                "max_bytes": {"type": "integer", "description": "UTF-8 输出字节上限，默认 51200", "minimum": 1},
                "max_line_length": {"type": "integer", "description": "单行字符上限，默认 2000", "minimum": 1},
            },
            "required": ["path"],
        },
    },
}

LIST_DIRECTORY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_directory",
        "description": "列出本地目录中的文件和子目录。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "目录绝对路径"},
            },
            "required": ["path"],
        },
    },
}

EXECUTE_PYTHON_CODE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "execute_python_code",
        "description": "执行 PyQGIS Python 代码片段（需要完全控制权限）。",
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python 代码"},
            },
            "required": ["code"],
        },
    },
}

RUN_SHELL_COMMAND_SCHEMA = {
    "type": "function",
    "function": {
        "name": "run_shell_command",
        "description": "执行系统 shell 命令（Windows/macOS/Linux 跨平台，需要完全控制权限）。",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "shell 命令"},
                "timeout": {"type": "integer", "description": "超时秒数，默认 30"},
            },
            "required": ["command"],
        },
    },
}

DOWNLOAD_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "download_file",
        "description": "从 URL 下载文件到本地。",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "文件 URL"},
                "output_path": {"type": "string", "description": "本地保存路径"},
                "timeout": {"type": "integer", "description": "超时秒数，默认 60"},
            },
            "required": ["url", "output_path"],
        },
    },
}

GET_SYSTEM_INFO_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_system_info",
        "description": "获取当前系统信息（平台、Python 版本、当前时间等）。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

GET_CURRENT_TIME_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_current_time",
        "description": "获取当前日期时间。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

EDIT_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "edit_file",
        "description": "在本地文本文件中查找并替换内容。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文件绝对路径"},
                "old_text": {"type": "string", "description": "要替换的文本"},
                "new_text": {"type": "string", "description": "新文本"},
            },
            "required": ["path", "old_text", "new_text"],
        },
    },
}

READ_WORD_DOCUMENT_SCHEMA = {
    "type": "function",
    "function": {
        "name": "read_word_document",
        "description": "读取 .docx 文档的纯文本内容。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "docx 文件绝对路径"},
                "max_length": {"type": "integer", "description": "最大返回字符数，默认 20000"},
            },
            "required": ["path"],
        },
    },
}

READ_EXCEL_WORKBOOK_SCHEMA = {
    "type": "function",
    "function": {
        "name": "read_excel_workbook",
        "description": "读取 Excel 工作簿的指定工作表内容。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "xlsx/xls 文件绝对路径"},
                "sheet_name": {"type": "string", "description": "工作表名称，留空读取第一张"},
                "max_rows": {"type": "integer", "description": "最大返回行数，默认 200"},
            },
            "required": ["path"],
        },
    },
}

WRITE_EXCEL_FILE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "write_excel_file",
        "description": "将数据写入 Excel 文件（支持新建或覆盖）。",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "xlsx 文件绝对路径"},
                "sheet_name": {"type": "string", "description": "工作表名称，默认 Sheet1"},
                "data": {
                    "type": "array",
                    "description": "二维数据列表，第一项可为表头",
                    "items": {"type": "array"},
                },
            },
            "required": ["path", "data"],
        },
    },
}


@register_tool(FETCH_URL_SCHEMA)
def fetch_url(args: dict[str, Any]) -> dict[str, Any]:
    url = args.get("url", "")
    max_length = args.get("max_length", 8000)
    if not url:
        return {"error": "URL 为空"}
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; KanyuTools-AI/1.0)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
        encoding = "utf-8"
        content_type = resp.headers.get("Content-Type", "")
        m = re.search(r"charset=([\w-]+)", content_type, re.IGNORECASE)
        if m:
            encoding = m.group(1).lower()
        try:
            text = raw.decode(encoding, errors="replace")
        except LookupError:
            text = raw.decode("utf-8", errors="replace")
        text = re.sub(r"<script[^>]*>[\s\S]*?</script>", " ", text, flags=re.IGNORECASE)
        text = re.sub(r"<style[^>]*>[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return {
            "url": url,
            "length": len(text),
            "content": text[:max_length],
        }
    except urllib.error.HTTPError as exc:
        return {"error": f"HTTP {exc.code}: {exc.reason}"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(WEB_SEARCH_SCHEMA)
def web_search(args: dict[str, Any]) -> dict[str, Any]:
    query = args.get("query", "")
    num_results = args.get("num_results", 5)
    if not query:
        return {"error": "搜索关键词为空"}
    try:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded}"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; KanyuTools-AI/1.0)",
                "Accept": "text/html",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="replace")
        results: list[dict[str, str]] = []
        for link, snippet in re.findall(
            r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>.*?<a[^>]+class="result__snippet"[^>]*>(.*?)</a>',
            html,
            re.DOTALL | re.IGNORECASE,
        ):
            title = re.sub(r"<[^>]+>", "", link).strip()
            snippet_text = re.sub(r"<[^>]+>", "", snippet).strip()
            results.append({"title": title, "url": link, "snippet": snippet_text})
            if len(results) >= num_results:
                break
        if not results:
            for href, title in re.findall(
                r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
                html,
                re.DOTALL | re.IGNORECASE,
            ):
                title_text = re.sub(r"<[^>]+>", "", title).strip()
                results.append({"title": title_text, "url": href, "snippet": ""})
                if len(results) >= num_results:
                    break
        return {"query": query, "results": results}
    except Exception as exc:
        return {"error": str(exc)}


def _content_lines(text: str) -> list[str]:
    if not text:
        return []
    body = text[:-1] if text.endswith("\n") else text
    return body.split("\n")


def _iter_stream_lines(handle, max_line_length: int):
    while True:
        chunk = handle.readline(max_line_length + 2)
        if chunk == "":
            return
        has_newline = chunk.endswith("\n")
        raw = chunk[:-1] if has_newline else chunk
        while not has_newline:
            continuation = handle.readline(max_line_length + 2)
            if continuation == "":
                break
            has_newline = continuation.endswith("\n")
            if raw.endswith("\r"):
                body = continuation[:-1] if has_newline else continuation
                if body:
                    raw += body[:max(1, max_line_length + 2 - len(raw))]
        if raw.endswith("\r"):
            raw = raw[:-1]
        display = raw if len(raw) <= max_line_length else f"{raw[:max_line_length]}... (line truncated to {max_line_length} chars)"
        yield raw, display, has_newline


def _read_stream_window(handle, offset: int, limit: int, max_line_length: int, max_bytes: int) -> tuple[list[str], list[str], int, bool, bool]:
    selected_raw = []
    selected_display = []
    total_lines = 0
    output_bytes = 0
    truncated = False
    last_had_newline = False
    for raw, display, has_newline in _iter_stream_lines(handle, max_line_length):
        total_lines += 1
        last_had_newline = has_newline
        if total_lines < offset or len(selected_display) >= limit or truncated:
            continue
        byte_size = len(display.encode("utf-8")) + (1 if selected_display else 0)
        if output_bytes + byte_size > max_bytes:
            truncated = True
            continue
        output_bytes += byte_size
        selected_raw.append(raw)
        selected_display.append(display)
    return selected_raw, selected_display, total_lines, truncated, last_had_newline


def format_read_output(path: str, offset: int, lines: list[dict], total_lines: int, truncated_by_cap: bool = False) -> str:
    end_line = lines[-1]["number"] if lines else max(0, offset - 1)
    if truncated_by_cap and end_line < total_lines:
        footer = f"(Output capped. Showing lines {offset}-{end_line}. Use offset={end_line + 1} to continue.)"
    elif end_line < total_lines:
        footer = f"(Showing lines {offset}-{end_line} of {total_lines}. Use offset={end_line + 1} to continue.)"
    else:
        footer = f"(End of file - total {total_lines} lines)"
    numbered = "\n".join(f"{line['number']}: {line['text']}" for line in lines)
    body = f"{numbered}\n\n{footer}" if lines else footer
    return f"<path>{path}</path>\n<type>file</type>\n<content>\n{body}\n</content>"


def _bounded_integer(value, name: str, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} 必须是整数")
    if isinstance(value, float) and (not math.isfinite(value) or not value.is_integer()):
        raise ValueError(f"{name} 必须是整数")
    result = int(value)
    if result < minimum:
        raise ValueError(f"{name} 必须至少为 {minimum}")
    return result


@register_tool(READ_FILE_SCHEMA)
def read_file(args: dict[str, Any]) -> dict[str, Any]:
    path = args.get("path", "")
    if not path:
        return {"error": "路径为空"}
    try:
        offset = _bounded_integer(args.get("offset", 1), "offset", 1)
        limit = _bounded_integer(args["limit"], "limit", 1) if "limit" in args else 2000
        if limit > 2000:
            raise ValueError("limit 不能超过 2000")
        max_length = _bounded_integer(args["max_length"], "max_length", 0) if "max_length" in args else None
        max_bytes = _bounded_integer(args.get("max_bytes", 51200), "max_bytes", 1)
        max_line_length = _bounded_integer(args.get("max_line_length", 2000), "max_line_length", 1)
        p = os.path.expanduser(path)
        info = os.stat(p)
        if not stat.S_ISREG(info.st_mode):
            return {"error": f"不是普通文件：{p}", "code": "FS_NOT_REGULAR_FILE"}
        size = info.st_size
        if size > 5 * 1024 * 1024:
            return {"error": "文件超过 5MB，拒绝读取", "code": "FS_TOO_LARGE"}
        with open(p, "r", encoding="utf-8", errors="strict", newline="") as handle:
            selected_raw, selected_display, total_lines, byte_truncated, last_had_newline = _read_stream_window(
                handle, offset, limit, max_line_length, max_bytes
            )
        if offset > total_lines and not (total_lines == 0 and offset == 1):
            return {"error": f"offset {offset} 超出文件范围：{p}（共 {total_lines} 行）", "code": "FS_NOT_FOUND"}
        original_content = "\n".join(selected_raw) + ("\n" if last_had_newline else "")
        preserve_original = (
            offset == 1 and len(selected_display) == total_lines and not byte_truncated
            and selected_raw == selected_display and len(original_content.encode("utf-8")) <= max_bytes
        )
        window_content = original_content if preserve_original else "\n".join(selected_display)
        shown_content = window_content if max_length is None else window_content[:max_length]
        result = {
            "path": p,
            "size": size,
            "content": shown_content,
            "lines": [{"number": offset + index, "text": text} for index, text in enumerate(_content_lines(shown_content))],
            "total_lines": total_lines,
            "offset": offset,
        }
        end_line = result["lines"][-1]["number"] if result["lines"] else max(0, offset - 1)
        capped = (byte_truncated or len(shown_content) < len(window_content)) and len(result["lines"]) < limit and end_line < total_lines
        result["text"] = format_read_output(p, offset, result["lines"], total_lines, capped)
        language = read_lang_hint_for_path(p)
        if language is not None:
            result["lang"] = language
        return result
    except FileNotFoundError:
        return {"error": f"文件不存在：{p}", "code": "FS_NOT_FOUND"}
    except IsADirectoryError:
        return {"error": f"不是普通文件：{p}", "code": "FS_NOT_REGULAR_FILE"}
    except PermissionError as exc:
        return {"error": f"权限不足：{exc}", "code": "FS_PERMISSION_DENIED"}
    except UnicodeError as exc:
        return {"error": f"不是有效 UTF-8 文本：{exc}", "code": "FS_NOT_TEXT"}
    except OSError as exc:
        return {"error": f"I/O 错误：{exc}", "code": "FS_IO_ERROR"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(LIST_DIRECTORY_SCHEMA)
def list_directory(args: dict[str, Any]) -> dict[str, Any]:
    path = args.get("path", "")
    if not path:
        return {"error": "路径为空"}
    try:
        p = os.path.expanduser(path)
        if not os.path.isdir(p):
            return {"error": f"目录不存在：{p}"}
        entries = []
        for name in sorted(os.listdir(p)):
            full = os.path.join(p, name)
            entries.append({
                "name": name,
                "type": "directory" if os.path.isdir(full) else "file",
                "size": os.path.getsize(full) if os.path.isfile(full) else 0,
            })
        return {"path": p, "entries": entries}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(EXECUTE_PYTHON_CODE_SCHEMA)
def execute_python_code(args: dict[str, Any]) -> dict[str, Any]:
    code = args.get("code", "")
    namespace = {
        "iface": get_iface(),
        "project": QgsProject.instance(),
        "QgsProject": QgsProject,
        "QgsVectorLayer": QgsVectorLayer,
        "QgsFeature": QgsFeature,
        "QgsGeometry": QgsGeometry,
        "QgsExpression": QgsExpression,
        "QgsCoordinateReferenceSystem": QgsCoordinateReferenceSystem,
    }
    stdout = io.StringIO()
    stderr = io.StringIO()
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            exec(code, namespace)
        return {
            "message": "代码执行完成",
            "stdout": stdout.getvalue()[-20000:],
            "stderr": stderr.getvalue()[-20000:],
        }
    except Exception as exc:
        return {
            "error": str(exc),
            "stdout": stdout.getvalue()[-20000:],
            "stderr": stderr.getvalue()[-20000:],
        }


@register_tool(RUN_SHELL_COMMAND_SCHEMA)
def run_shell_command(args: dict[str, Any]) -> dict[str, Any]:
    command = args.get("command", "")
    timeout = args.get("timeout", 30)
    if not command:
        return {"error": "命令为空"}
    try:
        use_shell = os.name == "nt"
        if use_shell:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        else:
            parts = shlex.split(command)
            result = subprocess.run(
                parts,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        return {
            "returncode": result.returncode,
            "stdout": result.stdout[:20000],
            "stderr": result.stderr[:20000],
        }
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(DOWNLOAD_FILE_SCHEMA)
def download_file(args: dict[str, Any]) -> dict[str, Any]:
    url = args.get("url", "")
    output_path = os.path.expanduser(args.get("output_path", ""))
    timeout = args.get("timeout", 60)
    if not url or not output_path:
        return {"error": "URL 或输出路径为空"}
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (compatible; KanyuTools-AI/1.0)"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp, open(output_path, "wb") as f:
            f.write(resp.read())
        return {"output_path": output_path, "message": "下载完成"}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(GET_SYSTEM_INFO_SCHEMA)
def get_system_info(args: dict[str, Any]) -> dict[str, Any]:
    return {
        "platform": os.name,
        "os": os.uname().sysname if hasattr(os, "uname") else "unknown",
        "current_directory": os.getcwd(),
        "python_version": f"{os.sys.version_info.major}.{os.sys.version_info.minor}.{os.sys.version_info.micro}",
        "home": str(Path.home()),
    }


@register_tool(GET_CURRENT_TIME_SCHEMA)
def get_current_time(args: dict[str, Any]) -> dict[str, Any]:
    return {"datetime": datetime.now().isoformat()}


@register_tool(EDIT_FILE_SCHEMA)
def edit_file(args: dict[str, Any]) -> dict[str, Any]:
    path = os.path.expanduser(args.get("path", ""))
    old_text = args.get("old_text", "")
    new_text = args.get("new_text", "")
    if not path or old_text == "":
        return {"error": "路径或旧文本为空"}
    try:
        p = Path(path)
        content = p.read_text(encoding="utf-8", errors="replace")
        if old_text not in content:
            return {"error": "未找到要替换的文本"}
        updated = content.replace(old_text, new_text)
        p.write_text(updated, encoding="utf-8")
        available = len(content.encode("utf-8")) <= 5 * 1024 * 1024 and len(updated.encode("utf-8")) <= 5 * 1024 * 1024
        snapshot = {
            "available": available,
            "before": content if available else "",
            "after": updated if available else "",
        }
        if not available:
            snapshot["oversized"] = True
        return {"message": "文件已更新", "snapshot": snapshot}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(READ_WORD_DOCUMENT_SCHEMA)
def read_word_document(args: dict[str, Any]) -> dict[str, Any]:
    path = os.path.expanduser(args.get("path", ""))
    max_length = args.get("max_length", 20000)
    if not path or not os.path.isfile(path):
        return {"error": "文件不存在"}
    try:
        with zipfile.ZipFile(path) as zf:
            xml = zf.read("word/document.xml").decode("utf-8", errors="replace")
        root = ET.fromstring(xml)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = []
        for p in root.findall(".//w:p", ns):
            texts = [node.text or "" for node in p.findall(".//w:t", ns)]
            paragraphs.append("".join(texts))
        content = "\n".join(paragraphs)
        return {"path": path, "length": len(content), "content": content[:max_length]}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(READ_EXCEL_WORKBOOK_SCHEMA)
def read_excel_workbook(args: dict[str, Any]) -> dict[str, Any]:
    path = os.path.expanduser(args.get("path", ""))
    sheet_name = args.get("sheet_name", "")
    max_rows = args.get("max_rows", 200)
    if not path or not os.path.isfile(path):
        return {"error": "文件不存在"}
    try:
        import openpyxl

        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        sheet = wb[sheet_name] if sheet_name else wb.active
        rows = []
        for i, row in enumerate(sheet.iter_rows(values_only=True)):
            if i >= max_rows:
                break
            rows.append([str(cell) if cell is not None else "" for cell in row])
        return {"path": path, "sheet": sheet.title, "rows": rows}
    except Exception as exc:
        return {"error": str(exc)}


@register_tool(WRITE_EXCEL_FILE_SCHEMA)
def write_excel_file(args: dict[str, Any]) -> dict[str, Any]:
    path = os.path.expanduser(args.get("path", ""))
    sheet_name = args.get("sheet_name", "Sheet1")
    data = args.get("data", [])
    if not path:
        return {"error": "路径为空"}
    try:
        import openpyxl

        wb = openpyxl.Workbook()
        ws = wb.active
        if ws is None:
            return {"error": "无法创建工作表"}
        ws.title = sheet_name
        for row in data:
            ws.append(row)
        wb.save(path)
        return {"path": path, "sheet": sheet_name, "rows_written": len(data)}
    except Exception as exc:
        return {"error": str(exc)}
