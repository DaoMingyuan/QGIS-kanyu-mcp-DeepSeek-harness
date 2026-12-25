from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProcessingTaskSafetyTests(unittest.TestCase):
    def test_cancel_processing_requires_explicit_task_id(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "processing_task_safety_runtime.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Explicit task cancellation guard: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
