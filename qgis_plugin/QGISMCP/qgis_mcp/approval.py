from __future__ import annotations

import fnmatch
import json
import time
from dataclasses import dataclass
from typing import Any

from .permissions import (
    LEVEL_READ,
    TOOL_PERMISSIONS,
    can_execute,
    is_result_protected_tool,
    level_label,
)

APPROVAL_ASK = "ask"
APPROVAL_AUTO = "auto"
APPROVAL_YOLO = "yolo"
APPROVAL_MODES = {APPROVAL_ASK, APPROVAL_AUTO, APPROVAL_YOLO}
APPROVAL_LABELS = {
    APPROVAL_ASK: "询问审批",
    APPROVAL_AUTO: "自动执行",
    APPROVAL_YOLO: "完全放行",
}


@dataclass(frozen=True)
class ApprovalDecision:
    """Tool execution decision used by the Reasonix-style workbench."""

    decision: str  # allow|ask|deny
    reason: str
    read_only: bool
    required_level: int
    current_level: int
    mode: str
    subjects: list[str]

    @property
    def allowed_without_prompt(self) -> bool:
        return self.decision == "allow"

    @property
    def needs_prompt(self) -> bool:
        return self.decision == "ask"

    def to_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision,
            "reason": self.reason,
            "read_only": self.read_only,
            "required_level": self.required_level,
            "required_label": level_label(self.required_level),
            "current_level": self.current_level,
            "current_label": level_label(self.current_level),
            "mode": self.mode,
            "subjects": list(self.subjects),
        }


def normalize_approval_mode(mode: Any) -> str:
    value = str(mode or APPROVAL_ASK).strip().lower()
    return value if value in APPROVAL_MODES else APPROVAL_ASK


def approval_mode_label(mode: Any) -> str:
    return APPROVAL_LABELS.get(normalize_approval_mode(mode), APPROVAL_LABELS[APPROVAL_ASK])


def is_read_only_tool(tool_name: str) -> bool:
    return TOOL_PERMISSIONS.get(tool_name, 3) <= LEVEL_READ


def tool_domain(tool_name: str) -> str:
    """Return a compact domain label for settings/catalog/UI grouping."""
    prefixes = (
        ("layout", "layouts"),
        ("atlas", "layouts"),
        ("layer_tree", "layer_tree"),
        ("raster", "rasters"),
        ("vision", "vision"),
        ("image", "vision"),
        ("segment_image", "vision"),
        ("canvas", "canvas"),
        ("map_theme", "map_themes"),
        ("processing", "processing"),
        ("python_toolbox", "python_toolbox"),
        ("toolbox", "python_toolbox"),
        ("qgis", "settings"),
        ("project", "project"),
        ("field", "attributes"),
        ("geometry", "features"),
        ("feature", "features"),
        ("symbol", "symbology"),
        ("label", "symbology"),
        ("file", "files"),
    )
    for token, domain in prefixes:
        if token in tool_name:
            return domain
    if tool_name.startswith(("list_", "get_", "describe_", "count_")):
        return "read"
    if tool_name in {"execute_python_code", "run_shell_command", "run_pyqgis_api"}:
        return "system"
    return "general"


def extract_subjects(arguments: dict[str, Any] | None) -> list[str]:
    """Extract stable approval subjects from common QGIS/tool argument names."""
    if not isinstance(arguments, dict):
        return []
    keys = (
        "layer",
        "layer_name",
        "layer_id",
        "group",
        "group_name",
        "layout",
        "layout_name",
        "item",
        "item_id",
        "field",
        "field_name",
        "path",
        "file",
        "filename",
        "output",
        "output_path",
        "destination",
        "url",
        "uri",
        "name",
    )
    subjects: list[str] = []
    for key in keys:
        value = arguments.get(key)
        if value in (None, ""):
            continue
        if isinstance(value, (list, tuple, set)):
            subjects.extend(str(v) for v in value if str(v).strip())
        elif isinstance(value, dict):
            subjects.append(json.dumps(value, ensure_ascii=False, sort_keys=True)[:160])
        else:
            subjects.append(str(value))
    seen: set[str] = set()
    result: list[str] = []
    for subject in subjects:
        subject = subject.strip()
        if subject and subject not in seen:
            seen.add(subject)
            result.append(subject)
    return result[:8]


def _rules(settings: dict[str, Any], key: str) -> list[str]:
    rules = settings.get("approval_rules", {})
    if not isinstance(rules, dict):
        return []
    values = rules.get(key, [])
    if not isinstance(values, list):
        return []
    return [str(value).strip() for value in values if str(value).strip()]


def _rule_matches(rule: str, tool_name: str, subjects: list[str]) -> bool:
    """Match Tool, Tool:subject, domain:* and shell-like globs."""
    domain = tool_domain(tool_name)
    candidates = [tool_name, f"{domain}:*", f"{domain}:{tool_name}"]
    candidates.extend(f"{tool_name}:{subject}" for subject in subjects)
    candidates.extend(f"{domain}:{subject}" for subject in subjects)
    return any(fnmatch.fnmatchcase(candidate, rule) for candidate in candidates)


def decide_tool_approval(
    tool_name: str,
    arguments: dict[str, Any] | None,
    settings: dict[str, Any],
    *,
    read_only: bool | None = None,
    required_level: int | None = None,
) -> ApprovalDecision:
    """Pure approval policy: deny > ask > allow > fallback.

    This mirrors the Reasonix idea without coupling the agent loop to a concrete
    UI.  QGIS UI code decides how to resolve the returned "ask" state.
    """
    try:
        configured_level = int(settings.get("permission_level", 1))
    except Exception:
        configured_level = 1
    try:
        ceiling = int(settings.get("permission_ceiling", configured_level))
    except Exception:
        ceiling = configured_level
    current_level = min(max(configured_level, 1), min(max(ceiling, 1), 3))
    required = TOOL_PERMISSIONS.get(tool_name, 3)
    if required_level is not None:
        try:
            required = int(required_level)
        except (TypeError, ValueError):
            required = 3
        if required not in {1, 2, 3}:
            required = 3
    subjects = extract_subjects(arguments)
    mode = normalize_approval_mode(settings.get("tool_approval_mode", APPROVAL_ASK))
    if read_only is None:
        read_only = is_read_only_tool(tool_name)

    if current_level < required:
        return ApprovalDecision(
            "deny",
            f"权限不足：需要 {level_label(required)}，当前为 {level_label(current_level)}",
            bool(read_only),
            required,
            current_level,
            mode,
            subjects,
        )

    # Explicit deny rules always win. In full-control + no-approval mode the
    # user's current session intent is to execute permitted tools without UI
    # interruption; result protection still guides the prompt and logs, but it
    # must not force a dialog in this mode.
    if any(_rule_matches(rule, tool_name, subjects) for rule in _rules(settings, "deny")):
        return ApprovalDecision(
            "deny",
            "匹配审批规则 deny",
            bool(read_only),
            required,
            current_level,
            mode,
            subjects,
        )

    if current_level >= 3 and mode == APPROVAL_YOLO:
        return ApprovalDecision(
            "allow",
            "完全控制 · 不用审批：权限内工具默认执行",
            bool(read_only),
            required,
            current_level,
            mode,
            subjects,
        )

    if is_result_protected_tool(tool_name, arguments):
        return ApprovalDecision(
            "ask",
            "成果保护：删除、移除、清空、覆盖或任意代码执行类操作必须确认",
            bool(read_only),
            required,
            current_level,
            mode,
            subjects,
        )

    if current_level >= 3:
        return ApprovalDecision(
            "allow",
            "完全控制模式：权限内工具直接执行",
            bool(read_only),
            required,
            current_level,
            mode,
            subjects,
        )

    for key, decision in (("ask", "ask"), ("allow", "allow")):
        if any(_rule_matches(rule, tool_name, subjects) for rule in _rules(settings, key)):
            return ApprovalDecision(
                decision,
                f"匹配审批规则 {key}",
                bool(read_only),
                required,
                current_level,
                mode,
                subjects,
            )

    if read_only:
        return ApprovalDecision(
            "allow",
            "只读工具自动执行",
            True,
            required,
            current_level,
            mode,
            subjects,
        )
    if mode == APPROVAL_YOLO:
        return ApprovalDecision("allow", "完全放行模式允许写入工具", False, required, current_level, mode, subjects)
    if mode == APPROVAL_AUTO:
        return ApprovalDecision("allow", "自动模式允许写入工具", False, required, current_level, mode, subjects)
    return ApprovalDecision("ask", "写入/修改工具需要用户审批", False, required, current_level, mode, subjects)


def build_tool_preview(
    tool_name: str,
    arguments: dict[str, Any] | None,
    qgis_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generic non-mutating preview for tools without a dedicated previewer."""
    args = arguments if isinstance(arguments, dict) else {}
    subjects = extract_subjects(args)
    required = TOOL_PERMISSIONS.get(tool_name, 3)
    context = qgis_context if isinstance(qgis_context, dict) else {}
    project = context.get("project", {}) if isinstance(context.get("project"), dict) else {}
    return {
        "tool": tool_name,
        "domain": tool_domain(tool_name),
        "read_only": is_read_only_tool(tool_name),
        "required_level": required,
        "required_label": level_label(required),
        "subjects": subjects,
        "arguments": args,
        "project_title": project.get("title") or project.get("file_name") or "当前 QGIS 工程",
        "can_undo": tool_name not in {"run_shell_command", "execute_python_code", "run_pyqgis_api"},
        "generated_at": time.time(),
        "summary": summarize_tool_call(tool_name, args),
    }


def summarize_tool_call(tool_name: str, arguments: dict[str, Any] | None) -> str:
    args = arguments if isinstance(arguments, dict) else {}
    subjects = extract_subjects(args)
    if subjects:
        return f"{tool_name} → {', '.join(subjects[:3])}"
    if args:
        keys = ", ".join(sorted(args.keys())[:5])
        return f"{tool_name} 参数：{keys}"
    return tool_name
