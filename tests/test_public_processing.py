from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp.public_processing import is_public_algorithm, require_public_algorithm


class PublicProcessingTests(unittest.TestCase):
    def test_public_provider_ids_and_rejection(self):
        for algorithm_id in (
            "native:buffer", "gdal:cliprasterbyextent", "qgis:fieldcalculator",
            "grass:r.mapcalc", "3d:demtexture", "pdal:info",
        ):
            with self.subTest(algorithm_id=algorithm_id):
                self.assertTrue(is_public_algorithm(algorithm_id))
                self.assertIsNone(require_public_algorithm(algorithm_id))
        for algorithm_id in ("commercial:private_algorithm", "script:custom", "model:composite", "project:composite"):
            with self.subTest(algorithm_id=algorithm_id):
                self.assertFalse(is_public_algorithm(algorithm_id))
                rejected = require_public_algorithm(algorithm_id)
                self.assertEqual(rejected["code"], "PUBLIC_ALGORITHM_REQUIRED")

    def test_all_processing_surfaces_filter_private_algorithms(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tests" / "public_processing_runtime.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Processing public-provider surfaces: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
