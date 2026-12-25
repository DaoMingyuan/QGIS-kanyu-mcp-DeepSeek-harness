from __future__ import annotations

import base64
import mimetypes
import re
import tempfile
import time
from pathlib import Path
from typing import Any

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QImage

_VISUAL_OUTPUT_DIR = Path(tempfile.gettempdir()) / "kanyu_mcp_visuals"
_DEFAULT_INLINE_LIMIT_BYTES = 1_250_000
_DEFAULT_INLINE_MAX_DIMENSION = 1600


def normalize_image_format(value: Any, default: str = "png") -> str:
    text = str(value or default).strip().lower().lstrip(".")
    if text in {"jpg", "jpeg"}:
        return "jpg"
    if text in {"png", "webp"}:
        return text
    return default


def visual_output_path(prefix: str, label: str = "", image_format: str = "png") -> str:
    safe_label = re.sub(r"[^0-9A-Za-z_\-\u4e00-\u9fff]+", "_", str(label or "").strip()).strip("_")
    suffix = f"_{safe_label}" if safe_label else ""
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    _VISUAL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return str(_VISUAL_OUTPUT_DIR / f"{prefix}{suffix}_{timestamp}.{normalize_image_format(image_format)}")


def ensure_image_suffix(path: str, image_format: str = "png") -> str:
    target = Path(path).expanduser()
    fmt = normalize_image_format(image_format)
    if target.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
        target = target.with_suffix(f".{fmt}")
    target.parent.mkdir(parents=True, exist_ok=True)
    return str(target)


def _qt_enum(container: Any, nested: str, name: str, fallback: str) -> Any:
    value = getattr(container, fallback, None)
    nested_obj = getattr(container, nested, None)
    if nested_obj is not None:
        value = getattr(nested_obj, name, value)
    return value


def _image_size(path: Path) -> tuple[int, int]:
    try:
        image = QImage(str(path))
        if hasattr(image, "isNull") and image.isNull():
            return 0, 0
        return int(image.width()), int(image.height())
    except Exception:
        return 0, 0


def _mime_type(path: Path) -> str:
    guessed, _ = mimetypes.guess_type(str(path))
    return guessed or "image/png"


def _scaled_preview_path(path: Path, max_dimension: int) -> tuple[Path, int, int, bool]:
    width, height = _image_size(path)
    if max_dimension <= 0 or width <= max_dimension and height <= max_dimension:
        return path, width, height, False
    try:
        image = QImage(str(path))
        aspect = _qt_enum(Qt, "AspectRatioMode", "KeepAspectRatio", "KeepAspectRatio")
        transform = _qt_enum(Qt, "TransformationMode", "SmoothTransformation", "SmoothTransformation")
        scaled = image.scaled(max_dimension, max_dimension, aspect, transform)
        preview = path.with_name(f"{path.stem}_ai_preview.png")
        if scaled.save(str(preview), "PNG"):
            preview_width, preview_height = _image_size(preview)
            return preview, preview_width or width, preview_height or height, True
    except Exception:
        pass
    return path, width, height, False


def _inline_image_payload(
    path: Path,
    *,
    max_inline_bytes: int,
    max_inline_dimension: int,
) -> dict[str, Any]:
    inline_path, width, height, scaled = _scaled_preview_path(path, max_inline_dimension)
    try:
        raw = inline_path.read_bytes()
    except Exception as exc:
        return {"inline": False, "error": f"读取图片失败：{exc}", "width": width, "height": height}
    if len(raw) > max_inline_bytes:
        return {
            "inline": False,
            "error": f"图片超过内联上限：{len(raw)} bytes > {max_inline_bytes} bytes",
            "path": str(inline_path),
            "width": width,
            "height": height,
            "byte_size": len(raw),
            "scaled": scaled,
        }
    return {
        "inline": True,
        "path": str(inline_path),
        "mime_type": _mime_type(inline_path),
        "width": width,
        "height": height,
        "byte_size": len(raw),
        "scaled": scaled,
        "data": base64.b64encode(raw).decode("ascii"),
    }


def build_visual_feedback_result(
    image_path: str,
    *,
    kind: str,
    title: str,
    metadata: dict[str, Any] | None = None,
    include_image: bool = True,
    max_inline_bytes: int = _DEFAULT_INLINE_LIMIT_BYTES,
    max_inline_dimension: int = _DEFAULT_INLINE_MAX_DIMENSION,
) -> dict[str, Any]:
    path = Path(image_path).expanduser()
    width, height = _image_size(path)
    result: dict[str, Any] = {
        "kind": kind,
        "title": title,
        "image_path": str(path),
        "image": {
            "path": str(path),
            "mime_type": _mime_type(path),
            "width": width,
            "height": height,
            "inline": False,
        },
        "image_ref": {"type": "local_file", "path": str(path)},
        "metadata": metadata or {},
        "ai_review_hint": (
            "请查看随工具结果返回的地图/布局图片，结合 extent、crs、scale、layout_items 等元数据，"
            "判断图层显示、标注遮挡、图例/比例尺/指北针、页面留白和整体制图效果，并提出可执行修正。"
        ),
    }
    if not include_image:
        return result

    inline = _inline_image_payload(
        path,
        max_inline_bytes=max(0, int(max_inline_bytes or _DEFAULT_INLINE_LIMIT_BYTES)),
        max_inline_dimension=max(0, int(max_inline_dimension or _DEFAULT_INLINE_MAX_DIMENSION)),
    )
    result["image"].update({k: v for k, v in inline.items() if k != "data"})
    if inline.get("inline") and inline.get("data"):
        result["mcp_images"] = [
            {
                "data": inline["data"],
                "mimeType": inline.get("mime_type", "image/png"),
                "title": title,
                "path": inline.get("path", str(path)),
            }
        ]
        result["image_ref"] = {
            "type": "mcp_image",
            "index": 0,
            "mime_type": inline.get("mime_type", "image/png"),
            "path": inline.get("path", str(path)),
        }
    return result
