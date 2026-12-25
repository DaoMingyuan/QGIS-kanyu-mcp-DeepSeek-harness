from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp.python_toolbox import render_processing_script, validate_processing_script_code


class ToolboxPublicBoundaryTests(unittest.TestCase):
    def test_wrapper_rejects_private_and_composite_algorithms(self):
        for algorithm_id in ("commercial:secret", "script:custom", "model:composite", "project:composite"):
            with self.subTest(algorithm_id=algorithm_id):
                with self.assertRaises(ValueError):
                    render_processing_script({
                        "toolbox_name": "public_test",
                        "tool_name": "wrapper",
                        "template": "processing_wrapper",
                        "processing_algorithm_id": algorithm_id,
                    })

    def test_custom_code_cannot_hide_private_processing_target(self):
        result = validate_processing_script_code(
            "import processing\n"
            "from qgis.core import QgsProcessingAlgorithm\n"
            "class Example(QgsProcessingAlgorithm):\n"
            "    def processAlgorithm(self, parameters, context, feedback):\n"
            "        return processing.run('commercial:secret', {})\n"
        )
        self.assertFalse(result["ok"])
        self.assertTrue(any("PUBLIC_ALGORITHM_REQUIRED" in error or "公开 QGIS" in error for error in result["errors"]))

    def test_generated_files_have_no_private_bridge_guidance(self):
        code = render_processing_script({
            "toolbox_name": "public_test",
            "tool_name": "wrapper",
            "template": "processing_wrapper",
            "processing_algorithm_id": "native:buffer",
        })
        self.assertNotIn("core_bridge", code)
        self.assertNotIn("堪舆工具箱 C++", code)
        self.assertNotIn("license", code.lower())


if __name__ == "__main__":
    unittest.main()
