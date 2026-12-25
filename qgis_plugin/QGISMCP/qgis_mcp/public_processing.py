from __future__ import annotations

from typing import Any


PUBLIC_PROVIDER_IDS = frozenset({
    "3d",
    "gdal",
    "grass",
    "model",
    "native",
    "pdal",
    "project",
    "qgis",
    "script",
})


def _provider_id(algorithm_id: str, algorithm: Any = None) -> str:
    if algorithm is not None:
        provider = getattr(algorithm, "provider", None)
        if callable(provider):
            owner = provider()
            if owner is not None and callable(getattr(owner, "id", None)):
                return str(owner.id()).strip().lower()
        identifier = getattr(algorithm, "id", None)
        if callable(identifier):
            algorithm_id = str(identifier())
    return str(algorithm_id or "").split(":", 1)[0].strip().lower()


def is_public_algorithm(algorithm_id: str, algorithm: Any = None) -> bool:
    return _provider_id(algorithm_id, algorithm) in PUBLIC_PROVIDER_IDS


def require_public_algorithm(algorithm_id: str, algorithm: Any = None) -> dict[str, Any] | None:
    if is_public_algorithm(algorithm_id, algorithm):
        return None
    return {
        "error": "仅允许调用公开 QGIS Processing 算法",
        "code": "PUBLIC_ALGORITHM_REQUIRED",
        "algorithm": algorithm_id,
    }
