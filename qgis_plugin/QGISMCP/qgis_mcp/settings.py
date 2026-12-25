from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class QgisMcpSettings:
    enabled: bool = True
    port: int = 18765
    permission_level: int = 1

    def validate(self) -> None:
        if not isinstance(self.enabled, bool):
            raise ValueError("QGISMCP enabled must be boolean")
        if isinstance(self.port, bool) or not isinstance(self.port, int) or not 0 <= self.port <= 65535:
            raise ValueError("QGISMCP port must be between 0 and 65535")
        if isinstance(self.permission_level, bool) or self.permission_level not in {1, 2, 3}:
            raise ValueError("QGISMCP permission_level must be 1, 2 or 3")


def _boolean(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"Invalid QGISMCP boolean value: {value}")


def load_settings(store: Any = None) -> QgisMcpSettings:
    if store is None:
        from qgis.core import QgsSettings

        store = QgsSettings()
    config = QgisMcpSettings(
        enabled=_boolean(store.value("QGISMCP/enabled", True)),
        port=int(store.value("QGISMCP/port", 18765)),
        permission_level=int(store.value("QGISMCP/permission_level", 1)),
    )
    config.validate()
    return config


def save_settings(store: Any, config: QgisMcpSettings) -> None:
    if store is None:
        from qgis.core import QgsSettings

        store = QgsSettings()
    config.validate()
    store.setValue("QGISMCP/enabled", config.enabled)
    store.setValue("QGISMCP/port", config.port)
    store.setValue("QGISMCP/permission_level", config.permission_level)
    store.sync()
