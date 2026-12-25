# QGIS 4.4 Plugin Migration Reference

Use this reference for plugins targeting QGIS 4.4 while retaining QGIS 4.0/4.2 compatibility. It supplements `qgis-4.2-migration.md`; do not discard the earlier behavioral notes.

## Release and runtime gate

- QGIS 4.4.0 was released on 2026-11-15 as an LTR candidate. QGIS 4.4 remains Qt6-only and uses the same `QGIS4/profiles/<profile>` tree as earlier 4.x releases.
- Measure `Qgis.QGIS_VERSION` and `Qgis.QGIS_VERSION_INT` in the running process. The 4.4.0 integer is `40400` (`major × 10000 + minor × 100 + patch`). Do not infer it from an install-folder name.
- Use `Qgis.QGIS_VERSION_INT >= 40400` only for a genuinely 4.4-dependent API. Keep `qgisMinimumVersion=4.0` when all used APIs remain compatible; do not raise the minimum merely because 4.4 is the newest baseline.
- Validate the lowest supported runtime and 4.4.0 directly. A source review without the target runtime is not a runtime acceptance test.

Official sources:

- [QGIS 4.4 changelog](https://changelog.qgis.org/en/version/4.4/)
- [QGIS 4.4.0 `QgsTextRenderer` source](https://raw.githubusercontent.com/qgis/QGIS/final-4_4_0/src/core/textrenderer/qgstextrenderer.h)
- [QGIS 4.2.3 `QgsTextRenderer` source](https://raw.githubusercontent.com/qgis/QGIS/final-4_2_3/src/core/textrenderer/qgstextrenderer.h)

## Text, labels, and layout compatibility

- `QgsTextRenderer.textWidth(context, format, textLines, fontMetrics=None)` and `textHeight(...)` retain their existing signatures in 4.4.0. `QgsRenderContext.setScaleFactor()`, `QgsTextFormat` millimetre sizing, and data-defined PAL positions remain the appropriate basis for exact print-text measurement.
- `drawTextOnLine()` and `drawDocumentOnLine()` add an optional `Qgis.TextAnchorPoint textAnchor` argument in 4.4. Existing callers do not need a new argument; code that needs end-of-text anchoring must gate it with `40400` or probe the callable on the actual runtime.
- A fixed em-ratio is not a portable substitute for measuring the actual font. Use the real QGIS text metrics and PAL `cornerPoints`, and retain a deterministic estimator only for app-less unit doubles. Do not tune product geometry to offscreen-font phantom metrics.
- When labels flip to remain upright, distinguish the stored logical angle from the angle actually rendered by PAL. Measure the final PAL box and use its center when auditing line clearance or translating a label during repair.
- Do not introduce QGIS text-metric calls into worker threads. Precompute and cache measurements before any parallel geometry pass.

## Survey-layout regression gate

For changes to point/line annotations or layout-to-CAD conversion, run the same real project through:

1. Horizontal, vertical, oblique, concave, and short-corner geometry.
2. No text-body intersection with its boundary, no point/line overlap, and the required minimum clearance.
3. Equal opposing-side clearance within the product's millimetre tolerance, with bounded displacement from the source edge midpoint.
4. Preferred point-label directions following the incident boundary angles rather than a fixed global direction.
5. DXF readback and a real AutoCAD plot when available, with no font substitution, text loss, or overlap regression.
6. The lowest supported QGIS runtime and 4.4.0, recording measured versions and process exit codes.

A layout-only pass is not proof of CAD fidelity. Conversely, a CAD-only check must not replace the live PAL/layout assertions.
