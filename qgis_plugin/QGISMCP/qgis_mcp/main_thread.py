from __future__ import annotations

import threading
from typing import Any

from qgis.PyQt.QtCore import QCoreApplication, QObject, QThread, pyqtSignal


class _ToolCall:
    def __init__(self) -> None:
        self.done = threading.Event()
        self.result: dict[str, Any] = {"error": "QGIS main-thread call did not complete"}


class MainThreadToolExecutor(QObject):
    _requested = pyqtSignal(str, dict, object)

    def __init__(self, registry: Any, timeout_seconds: float = 120.0) -> None:
        app = QCoreApplication.instance()
        if app is None:
            raise RuntimeError("QCoreApplication is required for QGIS tool execution")
        super().__init__()
        self.registry = registry
        self.timeout_seconds = float(timeout_seconds)
        self._closed = False
        self.moveToThread(app.thread())
        self._requested.connect(self._execute)

    def _run(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if self._closed:
            return {"error": "QGIS main-thread executor is closed", "code": "QGIS_EXECUTOR_CLOSED"}
        try:
            result = self.registry.call(name, arguments)
            return result if isinstance(result, dict) else {"result": result}
        except Exception as exc:
            return {"error": str(exc), "code": "QGIS_TOOL_EXECUTION_FAILED"}

    def _execute(self, name: str, arguments: dict[str, Any], call: _ToolCall) -> None:
        call.result = self._run(name, arguments)
        call.done.set()

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if self._closed:
            return {"error": "QGIS main-thread executor is closed", "code": "QGIS_EXECUTOR_CLOSED"}
        if QThread.currentThread() == self.thread():
            return self._run(name, arguments)
        call = _ToolCall()
        self._requested.emit(name, arguments, call)
        if not call.done.wait(self.timeout_seconds):
            return {"error": "QGIS main-thread call timed out", "code": "QGIS_MAIN_THREAD_TIMEOUT"}
        return call.result

    def close(self) -> None:
        self._closed = True
