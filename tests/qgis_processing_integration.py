from __future__ import annotations

from pathlib import Path
import os
import sys

from qgis.core import Qgis, QgsApplication, QgsFeature, QgsField, QgsProject, QgsVectorLayer
from qgis.PyQt.QtCore import QVariant


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))

from QGISMCP.qgis_mcp.tools import attributes, processing
from QGISMCP.qgis_mcp.public_processing import PUBLIC_PROVIDER_IDS


def main():
    print(f"QGIS_VERSION={Qgis.QGIS_VERSION}", flush=True)
    prefix_path = Path(os.environ.get("QGIS_PREFIX_PATH") or (Path(sys.executable).parent.parent / "qgis"))
    QgsApplication.setPrefixPath(str(prefix_path), True)
    app = QgsApplication([], False)
    try:
        processing_plugins = prefix_path / "python" / "plugins"
        if not processing_plugins.is_dir():
            raise RuntimeError(f"QGIS Processing plugins not found: {processing_plugins}")
        sys.path.append(str(processing_plugins))
        from processing.core.Processing import Processing

        Processing.initialize()
        layer = QgsVectorLayer("Point?crs=EPSG:4326", "statistics", "memory")
        assert layer.isValid()
        assert layer.dataProvider().addAttributes([QgsField("value", QVariant.Double)])
        layer.updateFields()
        features = []
        for index, value in enumerate((1.0, 2.0, 3.0, 4.0)):
            feature = QgsFeature(layer.fields())
            feature.setGeometry(None)
            feature.setAttribute("value", value)
            feature.setId(index + 1)
            features.append(feature)
        assert layer.dataProvider().addFeatures(features)
        QgsProject.instance().addMapLayer(layer)

        provider_ids = {item["id"] for item in processing.list_processing_providers({})}
        assert provider_ids == PUBLIC_PROVIDER_IDS, provider_ids
        algorithms = processing.list_processing_algorithms({"provider": "native", "filter": "buffer", "limit": 5})
        assert algorithms and all(item["id"].startswith("native:") for item in algorithms), algorithms
        help_result = processing.get_algorithm_help({"algorithm_id": "native:buffer"})
        assert help_result["id"] == "native:buffer", help_result

        summary = attributes.batch_field_statistics({"layer_name": "statistics", "field_names": ["value"]})
        assert summary["fields"]["value"] == {"total": 10.0, "maximum": 4.0, "minimum": 1.0, "average": 2.5, "count": 4}, summary

        result = processing.run_processing_algorithm({
            "algorithm": "native:buffer",
            "parameters": {"INPUT": layer, "DISTANCE": 1.0, "OUTPUT": "TEMPORARY_OUTPUT"},
            "load_output_layers": False,
        })
        assert "error" not in result, result
        assert result["algorithm"] == "native:buffer", result
        print("QGIS public Processing and C++ statistics: OK", flush=True)
    finally:
        QgsProject.instance().clear()
        app.exitQgis()


if __name__ == "__main__":
    main()
