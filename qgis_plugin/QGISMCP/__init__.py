def classFactory(iface):
    from .qgis_mcp_plugin import QgisMcpPlugin

    return QgisMcpPlugin(iface)
