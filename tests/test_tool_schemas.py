from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ToolSchemaTests(unittest.TestCase):
    def test_all_230_public_tools_have_valid_unique_schemas(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "validate_tool_runtime.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Total registered tools: 230", result.stdout)
        self.assertIn("Unordered tools: []", result.stdout)


if __name__ == "__main__":
    unittest.main()
