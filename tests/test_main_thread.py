from pathlib import Path
import os
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
QGIS_PYTHON = Path(os.environ.get("QGIS_PYTHON", r"C:\Program Files\QGIS 4.4.0\apps\Python312\python.exe"))


@unittest.skipUnless(QGIS_PYTHON.exists(), "QGIS bundled Python is required")
class MainThreadTests(unittest.TestCase):
    def test_calls_execute_on_qgis_main_thread(self):
        env = os.environ.copy()
        env["PYTHONPATH"] = str(QGIS_PYTHON.parents[1] / "qgis" / "python")
        env["PATH"] = str(QGIS_PYTHON.parents[2] / "bin") + os.pathsep + env.get("PATH", "")
        result = subprocess.run(
            [str(QGIS_PYTHON), "-u", str(ROOT / "tests" / "qgis_main_thread_probe.py")],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("main-thread calls: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
