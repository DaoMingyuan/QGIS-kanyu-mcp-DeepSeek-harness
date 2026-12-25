from __future__ import annotations

import http.client
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp.mcp_server import MCPServer


class _Registry:
    def __init__(self):
        self.calls = []

    def list_tools(self):
        return [{
            "type": "function",
            "function": {
                "name": "get_project_info",
                "description": "Read the current project",
                "parameters": {"type": "object", "properties": {}, "required": []},
            },
        }]

    def tool_catalog(self):
        return [{"name": "get_project_info", "read_only": True}]

    def call(self, name, arguments):
        self.calls.append((name, arguments))
        return {"result": {"project": "demo", "arguments": arguments}}


class McpServerTests(unittest.TestCase):
    def setUp(self):
        self.registry = _Registry()
        self.server = MCPServer(self.registry, port=0)
        self.port = self.server.start()

    def tearDown(self):
        self.server.stop()
        self.server.stop()

    def request(self, payload, *, path="/mcp", host=None, content_type="application/json"):
        body = payload if isinstance(payload, str) else json.dumps(payload)
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        headers = {"Content-Type": content_type}
        if host is not None:
            headers["Host"] = host
        connection.request("POST", path, body=body.encode("utf-8"), headers=headers)
        response = connection.getresponse()
        raw = response.read()
        data = json.loads(raw) if raw else None
        connection.close()
        return response.status, data

    def test_initialize_ping_and_tools_round_trip(self):
        status, initialized = self.request({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}},
        })
        self.assertEqual(status, 200)
        self.assertEqual(initialized["result"]["serverInfo"]["name"], "QGISMCP")
        self.assertEqual(initialized["result"]["protocolVersion"], "2025-11-25")

        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        connection.request("POST", "/mcp", body=json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}), headers={"Content-Type": "application/json"})
        response = connection.getresponse()
        self.assertEqual(response.status, 202)
        self.assertEqual(response.read(), b"")
        connection.close()

        status, pong = self.request({"jsonrpc": "2.0", "id": 2, "method": "ping", "params": {}})
        self.assertEqual((status, pong["result"]), (200, {}))

        status, listed = self.request({"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}})
        self.assertEqual(status, 200)
        self.assertEqual(listed["result"]["tools"][0]["name"], "get_project_info")
        self.assertTrue(listed["result"]["tools"][0]["annotations"]["readOnlyHint"])

        status, called = self.request({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "get_project_info", "arguments": {"detail": True}},
        })
        self.assertEqual(status, 200)
        self.assertEqual(called["result"]["structuredContent"]["project"], "demo")
        self.assertEqual(self.registry.calls, [("get_project_info", {"detail": True})])

    def test_request_boundaries_and_errors(self):
        status, invalid = self.request("{broken")
        self.assertEqual(status, 400)
        self.assertIn("invalid json", invalid["error"])

        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        connection.putrequest("POST", "/mcp")
        connection.putheader("Content-Type", "application/json")
        connection.putheader("Content-Length", str(4 * 1024 * 1024 + 1))
        connection.endheaders()
        response = connection.getresponse()
        self.assertEqual(response.status, 413)
        response.read()
        connection.close()

        status, _ = self.request({"jsonrpc": "2.0", "id": 5, "method": "ping", "params": {}}, host="attacker.example")
        self.assertEqual(status, 403)

        status, _ = self.request({"jsonrpc": "2.0", "id": 6, "method": "ping", "params": {}}, content_type="text/plain")
        self.assertEqual(status, 415)

        status, missing = self.request({"jsonrpc": "2.0", "id": 7, "method": "unknown/method", "params": {}})
        self.assertEqual(status, 200)
        self.assertEqual(missing["error"]["code"], -32601)

    def test_port_conflict_is_not_silently_reused(self):
        conflicting = MCPServer(self.registry, port=self.port)
        with self.assertRaises(OSError):
            conflicting.start()
        conflicting.stop()

    def test_custom_executor_runs_tool_calls(self):
        self.server.stop()
        calls = []

        def executor(name, arguments):
            calls.append((name, arguments))
            return {"result": {"executed": True}}

        self.server = MCPServer(self.registry, port=0, tool_executor=executor)
        self.port = self.server.start()
        status, called = self.request({"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "custom", "arguments": {}}})
        self.assertEqual(status, 200)
        self.assertTrue(called["result"]["structuredContent"]["executed"])
        self.assertEqual(calls, [("custom", {})])
        self.assertEqual(self.registry.calls, [])


if __name__ == "__main__":
    unittest.main()
