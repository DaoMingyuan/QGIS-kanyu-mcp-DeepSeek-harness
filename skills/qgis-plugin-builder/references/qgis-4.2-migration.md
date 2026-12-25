# QGIS 4.2 Plugin Migration Reference

Use this reference for plugins that target QGIS 4.2.0 or need to remain compatible with QGIS 4.0/4.1. It supplements, rather than replaces, the broader references in this skill.

Official sources:

- [QGIS 4.2 changelog](https://changelog.qgis.org/en/version/4.2/)
- [QGIS 4.2 `QgsProcessingFeedback` header](https://github.com/qgis/QGIS/blob/final-4_2_0/src/core/processing/qgsprocessingfeedback.h)
- [QGIS 4.2 `QgsGeometry` header](https://github.com/qgis/QGIS/blob/final-4_2_0/src/core/geometry/qgsgeometry.h)
- [QGIS 4 user-profile documentation](https://docs.qgis.org/testing/en/docs/user_manual/introduction/qgis_configuration.html)

## Target and runtime gate

QGIS 4.2.0 was released on 2026-07-03. It is Qt6-only and uses the QGIS4 profile tree. Check the loaded runtime before selecting version-specific behavior:

```python
from qgis.core import Qgis

QGIS_4_2 = Qgis.QGIS_VERSION_INT >= 40200
```

Set `qgisMinimumVersion=4.2` only when a feature cannot work without 4.2 APIs. For plugins supporting 4.0 or 4.1, put every 4.2 call behind `QGIS_4_2` and retain a tested compatible path. Do not use the installation directory name as the version check.

QGIS 4.2.1, 4.2.2, and 4.2.3 are pure bugfix patch releases (version integers `40201`, `40202`, and `40203` — the encoding is `major × 10000 + minor × 100 + patch`, measured on installed 4.2.2 runtime as `40202` and on installed 4.2.3 runtime as `40203`): per the official roadmap, patch releases carry no new features and no API changes. Keep the feature gate at `40200`; never gate on `40201`/`40202`/`40203`, because a patch-level gate has no API to detect and would wrongly exclude genuine 4.2.0 runtimes. Confirm the patch level by measuring `Qgis.QGIS_VERSION`/`Qgis.QGIS_VERSION_INT` and behavior on the target runtime — never by reading the installation directory name, which can disagree with the runtime actually loaded.

## Profiles, deployment, and test isolation

QGIS 4 separates its settings from QGIS 3 and performs a one-time copy of the loaded QGIS3 profile at first startup. Do not expect later changes to synchronize.

| Platform | QGIS 4 profile root | Settings file |
|---|---|---|
| Windows | `%AppData%\QGIS\QGIS4\profiles\<profile>` | `QGIS\QGIS4.ini` |
| Linux | `~/.local/share/QGIS/QGIS4/profiles/<profile>` | `QGIS/QGIS4.ini` |
| macOS | `~/Library/Application Support/QGIS/QGIS4/profiles/<profile>` | `QGIS/QGIS4.ini` |

- Install and inspect plugins in the QGIS4 profile. Keep QGIS3 paths only when deliberately testing a 3.x release.
- Use `qgis --profile <name>` or `--profiles-path <path>` to make a disposable test profile. Confirm the resulting `QGIS4.ini` exists before a foreground test.
- Do not copy, delete, or edit a production profile while validating a plugin. Test with a named disposable profile instead.

## Processing feedback: dynamic model counts

QGIS 4.2 adds `QgsProcessingFeedback.reportSourceLoaded()`, `featureAddedToSink()`, `featureSinkFinalized()`, and `resetFeatureSinkCounts()`. These APIs let Processing models show input/output counts during execution; sink notifications are throttled internally and finalization emits the exact final count.

For a custom Processing algorithm which creates a feature sink, report the source after resolving it, report each successfully written feature, and finalize the sink on every completed path:

```python
from qgis.core import Qgis

source = self.parameterAsSource(parameters, self.INPUT, context)
if Qgis.QGIS_VERSION_INT >= 40200:
    feedback.reportSourceLoaded(self.INPUT, source.featureCount())

sink, destination = self.parameterAsSink(
    parameters, self.OUTPUT, context, source.fields(), source.wkbType(), source.sourceCrs()
)
try:
    for feature in source.getFeatures():
        if feedback.isCanceled():
            break
        if sink.addFeature(feature):
            if Qgis.QGIS_VERSION_INT >= 40200:
                feedback.featureAddedToSink(self.OUTPUT)
finally:
    if Qgis.QGIS_VERSION_INT >= 40200:
        feedback.featureSinkFinalized(self.OUTPUT)
```

- Call `featureAddedToSink()` only after a successful sink write; do not fabricate counts or emit them from a worker after the algorithm has returned.
- Preserve `feedback.isCanceled()` checks. Dynamic count reporting does not make GUI, project, or layer-tree operations thread-safe.
- Add a QGIS-runtime regression that checks the new methods exist on 4.2 and that an output sink is finalized. For lower supported versions, assert the guarded path does not reference the methods.

## Geometry and cancellation

QGIS 4.2 exposes `QgsGeometry.concaveHullOfPolygons(lengthRatio, allowHoles=False, isTight=False, feedback=None)`. It requires valid, non-overlapping polygon or multipolygon input. It fills gaps between input polygons without intersecting their interiors.

`QgsGeometry.concaveHull(..., feedback=...)` and `QgsGeometry.subdivide(..., feedback=...)` also accept optional feedback in 4.2 for early cancellation. Pass the algorithm's feedback object for long-running operations, check the result and `lastError()`, and keep the 4.0/4.1 call signature in guarded compatibility code.

Before using concave hull of polygons, validate and normalize the input in the QGIS layer, then add tests for overlaps, null results, cancellation, and a valid multi-polygon fixture. Do not move protected computation from the native core to Python merely because PyQGIS exposes a new convenience API.

## Layout, expressions, CRS, and data sources

- Layout charts can now derive categories and colors from categorized, graduated, or rule-based vector renderers. Picture items can be clipped by a shape item. Geospatial PDF export can follow the layer-tree grouping/order/visibility, but requires an unlocked-layer map item. Add a rendered layout/PDF check when using any of these features.
- New expression functions are `scale_cubic_bezier()` and `concat_ws()`. Parse/evaluate expressions in the target runtime; guard them when supporting pre-4.2 versions.
- Topocentric CRS has a dedicated origin widget. Use the native selector/widget and assert the saved CRS and transform in a real project instead of constructing an untested PROJ string.
- FeatureServer/MapServer loading may occur in parallel. Do not assume a provider layer is ready during plugin import, provider registration, or project-load callbacks; defer dependent GUI work to a verified layer-ready path.
- STAC supports additional cloud object stores and cloud-optimized asset types. Probe provider support and report a clear capability error rather than promising support from a URI suffix alone.

## Optional feature gates

- Point-cloud work can use zipped virtual point clouds (`.vpz`), multiple overviews, per-layer elevation shading, and expression-driven color modifiers. Keep these paths optional and test a real point-cloud fixture.
- The medial-axis `extendToEdges` option depends on SFCGAL 2.3. Detect its availability at runtime before exposing it.
- QGIS Server supports FlatGeobuf OAPIF output and label-frame WMS parameters. Verify request/response behavior against the deployed server build, not desktop QGIS alone.

## QGIS 4.0 → 4.2 兼容速查

Verified 4.x API and behavior changes that affect plugins across the whole 4.0 → 4.2 line. Each row gives the symptom when unhandled, the replacement API, and the gate advice. Removals dated 4.0 are absent on every 4.x runtime (measured on 4.0.3, 4.2.0, and 4.2.2; headline removals spot-checked on 4.2.3), so duck-typing fallbacks for them run everywhere, not only on 4.2.

| API change | Since | Symptom | Replacement / compatible path | Gate advice |
|---|---|---|---|---|
| `QgsGeometry.boundary()` removed | 4.0 | `AttributeError` on every 4.x runtime; a naive ring fallback returns nothing for `GeometryCollection` inputs, so components can silently vanish | `geometry.constGet().boundary()` first, legacy call as the compat branch, manual fallback decomposes `asGeometryCollection()` members | Duck-typing (`hasattr`), never a version gate — the fallback executes on ALL 4.x runtimes, so its order matters everywhere |
| `QgsLayoutAtlas.currentFeature()` removed | 4.0 | `AttributeError` when reading the current atlas feature | `layout.reportContext().feature()` or `atlas.createExpressionContext().feature()` | Duck-typing on every 4.x runtime; verify on the lowest and latest supported versions |
| Layout view tool `currentTool()` removed | 4.2 | `AttributeError` when identifying the active layout designer tool | `view.tool()`, identified via `metaObject().className()` | Runtime probe on the installed build |
| Label data-defined alignment enum names | 4.2 names | A try/except around the 3.x name silently no-ops; pinned labels keep growing left from the anchor | `QgsPalLayerSettings.Property.Hali` / `Property.Vali` (NOT the 3.x `HaliAlignment`/`ValiAlignment`) | Probe the enum names against the installed runtime |
| Map-grid enums renamed | QGIS 4 | `AttributeError` on the old enum paths when configuring layout map grids | `Qgis.MapGridAnnotationDirection` / `Qgis.MapGridBorderSide` | Verify against the installed runtime |
| Per-page atlas paper size | 4.x behavior | `PaperWidth`/`PaperHeight` data definitions never apply (the enum exists but `QgsLayoutItem::applyDataDefinedSize` does not read it in 4.2); the live designer keeps a stale page size after atlas seeks | Data-define the page item's `ItemWidth`/`ItemHeight` and call `page.refreshItemSize()` after every atlas seek | Behavior test: a two-feature atlas must export two different page sizes |
| QGIS4 profile tree isolated from QGIS3 | 4.0 | Installing, testing, or cleaning through QGIS3 profile paths silently misses the real QGIS 4 plugin state | Use the QGIS4 profile paths in the table above; the one-time QGIS3 copy at first startup never re-syncs | Assert the installed plugin path sits under the selected QGIS4 test profile |

## Required 4.2 validation

Run these with the target `python-qgis.bat` before release:

1. Print `Qgis.QGIS_VERSION` and `Qgis.QGIS_VERSION_INT`; fail a 4.2-only build below `40200`.
2. Assert the installed plugin is under the selected QGIS4 test profile and has a matching fresh timestamp/hash.
3. Load/unload the plugin and Processing provider, then run representative algorithms with `qgis_process` or PyQGIS.
4. For each used 4.2 capability, execute a focused runtime probe and a behavior test: feedback counts, cancellation, geometry output, layout export, expression evaluation, provider availability, or server response.
5. Run the normal package/audit/ZIP gates; keep QGIS3 profiles, source references, tests, scripts, and native build inputs out of the distributed ZIP.
6. Rerun this whole checklist on the newest installed patch runtime (for example 4.2.3) in addition to the lowest supported one. Patch releases change no APIs, so any behavioral difference between patch levels is a product or harness bug, not a version feature.
