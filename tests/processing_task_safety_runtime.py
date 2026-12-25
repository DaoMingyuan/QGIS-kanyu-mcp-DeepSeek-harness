from pathlib import Path
import runpy


ROOT = Path(__file__).resolve().parents[1]
try:
    runpy.run_path(str(ROOT / "tests" / "validate_tool_runtime.py"))
except SystemExit as exc:
    if exc.code != 0:
        raise

from QGISMCP.qgis_mcp.tools import processing

result = processing.cancel_processing_task({})
assert result["code"] == "TASK_ID_REQUIRED", result
result = processing.cancel_processing_task({"task_id": ""})
assert result["code"] == "TASK_ID_REQUIRED", result
print("Explicit task cancellation guard: OK")
