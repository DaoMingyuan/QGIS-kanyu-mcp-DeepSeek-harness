from pathlib import Path
import sys
import threading

from qgis.PyQt.QtCore import QCoreApplication, QThread


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp.main_thread import MainThreadToolExecutor


class Registry:
    def __init__(self):
        self.main_thread = QThread.currentThread()

    def call(self, name, arguments):
        if name == "fail":
            raise ValueError("expected failure")
        return {
            "result": {
                "name": name,
                "arguments": arguments,
                "main": QThread.currentThread() == self.main_thread,
            }
        }


def main():
    app = QCoreApplication([])
    executor = MainThreadToolExecutor(Registry())
    direct = executor.call("direct", {})
    assert direct["result"]["main"] is True, direct
    results = []
    errors = []

    def worker():
        try:
            results.append(executor.call("worker", {"value": 42}))
            results.append(executor.call("fail", {}))
        except Exception as exc:
            errors.append(exc)

    thread = threading.Thread(target=worker)
    thread.start()
    import time
    started = time.monotonic()
    while thread.is_alive() and time.monotonic() - started < 10:
        app.processEvents()
        time.sleep(0.005)
    thread.join(timeout=1)
    assert not thread.is_alive(), "main-thread executor deadlocked"
    assert not errors, errors
    assert results[0]["result"]["main"] is True, results
    assert results[0]["result"]["arguments"] == {"value": 42}, results
    assert "expected failure" in results[1]["error"], results
    executor.close()
    assert "closed" in executor.call("after-close", {})["error"]
    print("main-thread calls: OK")


if __name__ == "__main__":
    main()
