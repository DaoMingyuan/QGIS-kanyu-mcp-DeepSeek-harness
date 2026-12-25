from pathlib import Path
import sys

from qgis.core import Qgis, QgsApplication, QgsSettings
from qgis.PyQt.QtCore import QCoreApplication
from qgis.PyQt.QtWidgets import QMainWindow


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "qgis_plugin"))
from QGISMCP.qgis_mcp_plugin import QgisMcpPlugin


class Iface:
    def __init__(self):
        self.window = QMainWindow()

    def mainWindow(self):
        return self.window

    def addPluginToMenu(self, *args):
        pass

    def addToolBarIcon(self, *args):
        pass

    def removePluginMenu(self, *args):
        pass

    def removeToolBarIcon(self, *args):
        pass


QCoreApplication.setOrganizationName("QGISMCPTest")
QCoreApplication.setApplicationName("E2E")
app = QgsApplication([], False)
settings = QgsSettings()
settings.setValue("QGISMCP/port", 18765)
settings.setValue("QGISMCP/permission_level", 1)
settings.setValue("QGISMCP/enabled", True)
settings.sync()
plugin = QgisMcpPlugin(Iface())
plugin.initGui()
print(f"QGISMCP_READY version={Qgis.QGIS_VERSION} port={plugin.port}", flush=True)
try:
    app.exec()
finally:
    plugin.unload()
    settings.clear()
    settings.sync()
    app.exitQgis()
