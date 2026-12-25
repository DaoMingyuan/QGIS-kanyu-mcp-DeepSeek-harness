from __future__ import annotations

from collections import deque
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable


_SUPPORTED_PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26")
_MAX_REQUEST_BYTES = 4 * 1024 * 1024
_MAX_MCP_IMAGES = 4


class _MCPHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def __init__(
        self,
        address: tuple[str, int],
        tool_registry: Any,
        tool_executor: Callable[[str, dict[str, Any]], dict[str, Any]] | None = None,
    ) -> None:
        self.tool_registry = tool_registry
        self.tool_executor = tool_executor
        self.recent_methods = deque(maxlen=64)
        super().__init__(address, _MCPHandler)


class _MCPHandler(BaseHTTPRequestHandler):
    """本机 HTTP 与 MCP JSON-RPC 兼容处理器。"""

    server: _MCPHTTPServer

    def log_message(self, format: str, *args: Any) -> None:
        # 插件内服务默认保持安静，QGIS 消息日志由上层统一管理。
        pass

    def _send_json(self, status: int, data: dict[str, Any] | list[Any]) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1")
        self.end_headers()
        self.wfile.write(body)

    def _read_payload(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "invalid content length"})
            return None
        if length <= 0:
            self._send_json(400, {"error": "empty body"})
            return None
        if length > _MAX_REQUEST_BYTES:
            self._send_json(413, {"error": "request body too large"})
            return None
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._send_json(400, {"error": f"invalid json: {exc}"})
            return None
        if not isinstance(payload, dict):
            self._send_json(400, {"error": "json body must be an object"})
            return None
        return payload

    def _mcp_tools(self) -> list[dict[str, Any]]:
        result = []
        catalog = {
            item.get("name"): item
            for item in self.server.tool_registry.tool_catalog()
            if isinstance(item, dict)
        }
        for schema in self.server.tool_registry.list_tools():
            function = schema["function"]
            name = function["name"]
            metadata = catalog.get(name, {})
            read_only = bool(metadata.get("read_only", False))
            result.append(
                {
                    "name": name,
                    "description": function.get("description", ""),
                    "inputSchema": function.get(
                        "parameters", {"type": "object", "properties": {}}
                    ),
                    "annotations": {
                        "readOnlyHint": read_only,
                        "destructiveHint": not read_only,
                        "idempotentHint": False,
                        "openWorldHint": True,
                    },
                }
            )
        return result

    def _call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if self.server.tool_executor is not None:
            return self.server.tool_executor(name, arguments)
        return self.server.tool_registry.call(name, arguments)

    def _host_allowed(self) -> bool:
        hostname = self.headers.get("Host", "").split(":", 1)[0].strip().lower()
        return hostname in {"127.0.0.1", "localhost"}

    def _request_allowed(self) -> bool:
        if not self._host_allowed():
            self._send_json(403, {"error": "local requests only"})
            return False
        content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            self._send_json(415, {"error": "application/json required"})
            return False
        return True

    def _extract_image_content(self, value: Any) -> list[dict[str, str]]:
        if not isinstance(value, dict):
            return []
        images = value.get("mcp_images", [])
        if isinstance(images, dict):
            images = [images]
        if not isinstance(images, list):
            return []
        content: list[dict[str, str]] = []
        for image in images[:_MAX_MCP_IMAGES]:
            if not isinstance(image, dict):
                continue
            data = image.get("data") or image.get("base64")
            mime_type = image.get("mimeType") or image.get("mime_type") or "image/png"
            if isinstance(data, str) and data.strip() and isinstance(mime_type, str):
                content.append({"type": "image", "data": data, "mimeType": mime_type})
        return content

    def _strip_transport_payload(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {
                str(key): self._strip_transport_payload(child)
                for key, child in value.items()
                if key not in {"mcp_images"}
            }
        if isinstance(value, list):
            return [self._strip_transport_payload(item) for item in value]
        return value

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Allow", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, MCP-Protocol-Version")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        if not self._host_allowed():
            self._send_json(403, {"error": "local requests only"})
            return
        if self.path == "/tools":
            tools = [s["function"]["name"] for s in self.server.tool_registry.list_tools()]
            self._send_json(200, {"tools": tools, "count": len(tools)})
        elif self.path == "/catalog":
            catalog = self.server.tool_registry.tool_catalog()
            self._send_json(200, {"tools": catalog, "count": len(catalog)})
        elif self.path == "/health":
            tools = self.server.tool_registry.list_tools()
            self._send_json(
                200,
                {
                    "status": "ok",
                    "service": "QGISMCP",
                    "tool_count": len(tools),
                    "protocol_versions": list(_SUPPORTED_PROTOCOL_VERSIONS),
                    "recent_methods": list(self.server.recent_methods),
                },
            )
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if not self._request_allowed():
            return
        if self.path not in ("/call", "/mcp"):
            self._send_json(404, {"error": "not found"})
            return
        payload = self._read_payload()
        if payload is None:
            return
        if self.path == "/call":
            self._handle_legacy_call(payload)
        else:
            self._handle_json_rpc(payload)

    def _handle_legacy_call(self, payload: dict[str, Any]) -> None:
        name = payload.get("name")
        arguments = payload.get("arguments", {})
        if not isinstance(name, str) or not name:
            self._send_json(400, {"error": "missing name"})
            return
        if not isinstance(arguments, dict):
            self._send_json(400, {"error": "arguments must be an object"})
            return
        self._send_json(200, self._call_tool(name, arguments))

    def _rpc_error(self, request_id: Any, code: int, message: str, status: int = 200) -> None:
        self._send_json(
            status,
            {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}},
        )

    def _handle_json_rpc(self, payload: dict[str, Any]) -> None:
        request_id = payload.get("id")
        if payload.get("jsonrpc") != "2.0":
            self._rpc_error(request_id, -32600, "Invalid Request", 400)
            return
        method = payload.get("method")
        params = payload.get("params", {})
        if not isinstance(method, str) or not isinstance(params, dict):
            self._rpc_error(request_id, -32600, "Invalid Request", 400)
            return
        self.server.recent_methods.append(method)

        if method == "notifications/initialized":
            self.send_response(202)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if method == "ping":
            self._send_json(200, {"jsonrpc": "2.0", "id": request_id, "result": {}})
            return
        if method == "initialize":
            requested = str(params.get("protocolVersion", ""))
            protocol = requested if requested in _SUPPORTED_PROTOCOL_VERSIONS else _SUPPORTED_PROTOCOL_VERSIONS[0]
            self._send_json(
                200,
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": protocol,
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": {"name": "QGISMCP", "version": "0.1.0"},
                    },
                },
            )
            return
        if method == "tools/list":
            self._send_json(
                200,
                {"jsonrpc": "2.0", "id": request_id, "result": {"tools": self._mcp_tools()}},
            )
            return
        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments", {})
            if not isinstance(name, str) or not name or not isinstance(arguments, dict):
                self._rpc_error(request_id, -32602, "Invalid params")
                return
            call_result = self._call_tool(name, arguments)
            is_error = "error" in call_result
            value = call_result.get("error") if is_error else call_result.get("result")
            image_content = [] if is_error else self._extract_image_content(value)
            structured_value = value if is_error else self._strip_transport_payload(value)
            text = json.dumps(structured_value, ensure_ascii=False)
            content = [{"type": "text", "text": text}]
            content.extend(image_content)
            self._send_json(
                200,
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "content": content,
                        "structuredContent": structured_value,
                        "isError": is_error,
                    },
                },
            )
            return
        self._rpc_error(request_id, -32601, "Method not found")


class MCPServer:
    """本机 MCP 服务；兼容旧 REST 端点并提供 `/mcp` JSON-RPC。"""

    def __init__(
        self,
        tool_registry: Any,
        port: int = 0,
        tool_executor: Callable[[str, dict[str, Any]], dict[str, Any]] | None = None,
    ) -> None:
        self.tool_registry = tool_registry
        self.tool_executor = tool_executor
        self.port = port
        self._httpd: _MCPHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> int:
        """启动服务，返回实际绑定的端口。重复调用会返回现有端口。"""
        if self._httpd is not None:
            return int(self._httpd.server_address[1])
        self._httpd = _MCPHTTPServer(("127.0.0.1", self.port), self.tool_registry, self.tool_executor)
        actual_port = int(self._httpd.server_address[1])
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            name=f"QGISMCP-{actual_port}",
            daemon=True,
        )
        self._thread.start()
        return actual_port

    def stop(self) -> None:
        httpd = self._httpd
        thread = self._thread
        self._httpd = None
        self._thread = None
        if httpd is not None:
            httpd.shutdown()
            httpd.server_close()
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=2)
