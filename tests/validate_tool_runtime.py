import sys
from pathlib import Path
from unittest.mock import MagicMock


qgis_mock = MagicMock()
qgis_core_mock = MagicMock()
qgis_pyqt_mock = MagicMock()


class MockEnum:
    Info = 0
    Warning = 1
    Critical = 2
    Success = 3


class MockPoint:
    def __init__(self, x, y):
        self._x = x
        self._y = y

    def x(self):
        return self._x

    def y(self):
        return self._y


class MockRectangle:
    def __init__(self, *args):
        self._coords = args if len(args) == 4 else (0, 0, 0, 0)

    def xMinimum(self):
        return self._coords[0]

    def yMinimum(self):
        return self._coords[1]

    def xMaximum(self):
        return self._coords[2]

    def yMaximum(self):
        return self._coords[3]


class MockCrs:
    def authid(self):
        return "EPSG:4326"

    def description(self):
        return "WGS 84"


class MockProject:
    def __init__(self):
        self._layers = {}

    def instance(self):
        return self

    def mapLayers(self):
        return self._layers


qgis_core_mock.Qgis = MagicMock()
qgis_core_mock.Qgis.MessageLevel = MockEnum
qgis_core_mock.QgsProject = MockProject
qgis_core_mock.QgsCoordinateReferenceSystem = MagicMock
qgis_core_mock.QgsRectangle = MockRectangle
qgis_core_mock.QgsPointXY = MockPoint
qgis_core_mock.QgsPoint = MockPoint

for name in (
    "QgsFeature", "QgsGeometry", "QgsExpression", "QgsExpressionContext",
    "QgsExpressionContextUtils", "QgsVectorLayer", "QgsRasterLayer", "QgsLayout",
    "QgsLayoutItem", "QgsAbstractGeometry", "QgsField", "QgsMapLayer",
    "QgsMapLayerStyle", "QgsDataSourceUri", "QgsRasterFileWriter",
    "QgsSingleBandGrayRenderer", "QgsRasterShader", "QgsSingleBandPseudoColorRenderer",
    "QgsGraduatedSymbolRenderer", "QgsCategorizedSymbolRenderer", "QgsSingleSymbolRenderer",
    "QgsHeatmapRenderer", "QgsGradientColorRamp", "QgsVectorLayerSimpleLabeling",
    "QgsTextFormat", "QgsProcessingRegistry", "QgsProcessingContext", "QgsProcessingFeedback",
    "QgsProcessingModelAlgorithm", "QgsSnappingConfig", "QgsLayoutExporter", "QgsLayoutPoint",
    "QgsLayoutSize", "QgsFillSymbol", "QgsLineSymbol", "QgsPrintLayout", "QgsBookmark",
    "QgsReferencedRectangle", "QgsProjectMetadata", "QgsInvertedPolygonRenderer",
    "QgsPointClusterRenderer", "QgsLayoutItemMap", "QgsLayoutItemLegend",
    "QgsLayoutItemScaleBar", "QgsLayoutItemLabel", "QgsLayoutItemArrow",
    "QgsLayoutItemAttributeTable", "QgsLayoutFrame", "QgsLayoutItemHtml",
    "QgsLayoutItemPicture", "QgsLayoutItemPage", "QgsLayoutItemMapGrid", "QgsMapSettings",
    "QgsLayerTreeGroup", "QgsLayerTreeLayer", "QgsStatisticalSummary",
):
    setattr(qgis_core_mock, name, MagicMock())

qgis_core_mock.QgsProviderRegistry = MagicMock(instance=lambda: MagicMock(providerList=lambda: []))
qgis_core_mock.QgsRasterBandStats = MagicMock(All=0)
qgis_core_mock.QgsColorRampShader = MagicMock(ColorRampItem=MagicMock, Interpolated=0)
qgis_core_mock.QgsRuleBasedRenderer = MagicMock(Rule=MagicMock)
qgis_core_mock.QgsSymbolLayer = MagicMock(PropertySize=0, PropertyStrokeWidth=1, PropertyAngle=2)
qgis_core_mock.QgsProperty = MagicMock(fromField=lambda field: None)
qgis_core_mock.QgsSymbol = MagicMock(defaultSymbol=lambda value: MagicMock())
qgis_core_mock.QgsStyle = MagicMock(defaultStyle=lambda: MagicMock(colorRamp=lambda name: None, colorRampNames=lambda: []))
qgis_core_mock.QgsPalLayerSettings = MagicMock(AroundPoint=0, OverPoint=1, Line=2, Curved=3, Horizontal=4)
qgis_core_mock.QgsApplication = MagicMock(processingRegistry=lambda: MagicMock(providers=lambda: [], algorithms=lambda: [], providerById=lambda value: None, algorithmById=lambda value: None))
qgis_core_mock.QgsUnitTypes = MagicMock(LayoutMillimeters=0, DistanceMeters=0, RenderPixels=0)
qgis_core_mock.QgsWkbTypes = MagicMock(PointGeometry=0, LineGeometry=1, PolygonGeometry=2, displayString=lambda value: "Point")
qgis_core_mock.QgsLayoutItemShape = MagicMock(ShapeType=MagicMock(Rectangle=0, Ellipse=1, Triangle=2))
qgis_core_mock.QgsMessageLog = MagicMock(logMessage=lambda *args, **kwargs: None)
qgis_core_mock.QgsSettings = MagicMock

qtcore = MagicMock()
qtcore.Qt = MagicMock(AlignLeft=1, AlignHCenter=2, AlignRight=3)
qtcore.QUrl = MagicMock
qtcore.QVariant = MagicMock(String=0, Int=1, Double=2, Bool=3)
qtgui = MagicMock()
qtgui.QColor = MagicMock
qtgui.QTransform = MagicMock

sys.modules.update({
    "qgis": qgis_mock,
    "qgis.core": qgis_core_mock,
    "qgis.PyQt": qgis_pyqt_mock,
    "qgis.PyQt.QtCore": qtcore,
    "qgis.PyQt.QtGui": qtgui,
    "qgis.PyQt.QtXml": MagicMock(),
})

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qgis_plugin"))

from QGISMCP.qgis_mcp.tools import ToolRegistry
from QGISMCP.qgis_mcp.tools.base import _REGISTERED_TOOLS, _TOOL_ORDER


registered_names = {tool.name for tool in _REGISTERED_TOOLS}
ordered_names = set(_TOOL_ORDER)
errors = []
if ordered_names - registered_names:
    errors.append(f"Missing registrations: {sorted(ordered_names - registered_names)}")
if len(registered_names) != len(_REGISTERED_TOOLS):
    errors.append("Duplicate tool names")
for tool in _REGISTERED_TOOLS:
    function = tool.schema.get("function", {})
    parameters = function.get("parameters", {})
    properties = parameters.get("properties", {})
    required = parameters.get("required", [])
    if not function.get("name") or parameters.get("type") != "object":
        errors.append(f"Invalid schema: {tool.name}")
    if any(name not in properties for name in required):
        errors.append(f"Unknown required property: {tool.name}")

for error in errors:
    print(f"ERROR: {error}")
print(f"Total registered tools: {len(_REGISTERED_TOOLS)}")
print(f"Total tools in _TOOL_ORDER: {len(_TOOL_ORDER)}")
print(f"Unordered tools: {sorted(registered_names - ordered_names)}")
print(f"Registry type: {ToolRegistry.__name__}")
raise SystemExit(1 if errors or len(_REGISTERED_TOOLS) != 230 or registered_names != ordered_names else 0)
