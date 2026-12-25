from __future__ import annotations

from typing import Any

from qgis.core import QgsLayerTreeGroup, QgsLayerTreeLayer, QgsProject

from .base import _layer_by_name, register_tool


def _build_tree_info(node: Any, depth: int = 0) -> dict[str, Any]:
    """递归提取图层树节点信息。"""
    info: dict[str, Any] = {
        "name": node.name() if hasattr(node, "name") else "",
        "type": "group" if isinstance(node, QgsLayerTreeGroup) else "layer",
        "visible": node.itemVisibilityChecked() if hasattr(node, "itemVisibilityChecked") else True,
        "expanded": node.isExpanded() if hasattr(node, "isExpanded") else True,
        "depth": depth,
    }
    if isinstance(node, QgsLayerTreeLayer):
        layer = node.layer()
        if layer is not None:
            info["layer_id"] = layer.id()
            info["layer_name"] = layer.name()
    if isinstance(node, QgsLayerTreeGroup):
        info["children"] = [_build_tree_info(child, depth + 1) for child in node.children()]
    return info


def _find_group(root: QgsLayerTreeGroup, name: str) -> QgsLayerTreeGroup | None:
    """按名称查找分组（支持嵌套）。"""
    if root.name() == name:
        return root
    return root.findGroup(name)


def _find_node_parent(root: QgsLayerTreeGroup, name: str) -> tuple[Any, QgsLayerTreeGroup] | tuple[None, None]:
    """按名称查找节点及其直接父分组。"""
    for child in root.children():
        if child.name() == name:
            return child, root
        if isinstance(child, QgsLayerTreeGroup):
            node, parent = _find_node_parent(child, name)
            if node is not None:
                return node, parent
    return None, None


LIST_LAYER_TREE_SCHEMA = {
    "type": "function",
    "function": {
        "name": "list_layer_tree",
        "description": "列出当前工程的图层树结构（分组、图层、可见性、展开状态）。",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
}

ADD_LAYER_GROUP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "add_layer_group",
        "description": "在图层树中创建新分组。可指定父分组，留空则创建在根节点。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "新分组名称"},
                "parent_group": {"type": "string", "description": "父分组名称，留空为根节点"},
            },
            "required": ["name"],
        },
    },
}

REMOVE_LAYER_GROUP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "remove_layer_group",
        "description": "删除指定分组及其子项。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "分组名称"},
            },
            "required": ["name"],
        },
    },
}

RENAME_LAYER_GROUP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "rename_layer_group",
        "description": "重命名图层树分组。",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "原分组名称"},
                "new_name": {"type": "string", "description": "新分组名称"},
            },
            "required": ["name", "new_name"],
        },
    },
}

MOVE_LAYER_TO_GROUP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "move_layer_to_group",
        "description": "将指定图层移动到目标分组。",
        "parameters": {
            "type": "object",
            "properties": {
                "layer_name": {"type": "string", "description": "图层名称"},
                "group_name": {"type": "string", "description": "目标分组名称，留空为根节点"},
            },
            "required": ["layer_name"],
        },
    },
}

SET_GROUP_VISIBILITY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_group_visibility",
        "description": "设置分组的可见性（同时影响其所有子项）。",
        "parameters": {
            "type": "object",
            "properties": {
                "group_name": {"type": "string", "description": "分组名称"},
                "visible": {"type": "boolean", "description": "是否可见"},
            },
            "required": ["group_name", "visible"],
        },
    },
}

SET_GROUP_EXPANDED_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_group_expanded",
        "description": "设置分组在图层树中的展开/折叠状态。",
        "parameters": {
            "type": "object",
            "properties": {
                "group_name": {"type": "string", "description": "分组名称"},
                "expanded": {"type": "boolean", "description": "是否展开"},
            },
            "required": ["group_name", "expanded"],
        },
    },
}


@register_tool(LIST_LAYER_TREE_SCHEMA)
def list_layer_tree(args: dict[str, Any]) -> dict[str, Any]:
    root = QgsProject.instance().layerTreeRoot()
    return {"tree": _build_tree_info(root)}


@register_tool(ADD_LAYER_GROUP_SCHEMA)
def add_layer_group(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "")
    parent_name = args.get("parent_group", "")
    root = QgsProject.instance().layerTreeRoot()
    parent = root
    if parent_name:
        found = _find_group(root, parent_name)
        if found is None:
            return {"error": f"父分组 {parent_name} 不存在"}
        parent = found
    if _find_group(parent, name):
        return {"error": f"分组 {name} 已存在"}
    group = parent.addGroup(name)
    return {"message": "分组已创建", "name": group.name()}


@register_tool(REMOVE_LAYER_GROUP_SCHEMA)
def remove_layer_group(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "")
    root = QgsProject.instance().layerTreeRoot()
    group = _find_group(root, name)
    if group is None:
        return {"error": f"分组 {name} 不存在"}
    if group is root:
        return {"error": "不能删除根节点"}
    parent = group.parent()
    if parent is not None:
        parent.removeChildNode(group)
    return {"message": f"分组 {name} 已删除"}


@register_tool(RENAME_LAYER_GROUP_SCHEMA)
def rename_layer_group(args: dict[str, Any]) -> dict[str, Any]:
    name = args.get("name", "")
    new_name = args.get("new_name", "")
    root = QgsProject.instance().layerTreeRoot()
    group = _find_group(root, name)
    if group is None:
        return {"error": f"分组 {name} 不存在"}
    if _find_group(root, new_name):
        return {"error": f"分组 {new_name} 已存在"}
    group.setName(new_name)
    return {"message": f"分组已重命名为 {new_name}"}


@register_tool(MOVE_LAYER_TO_GROUP_SCHEMA)
def move_layer_to_group(args: dict[str, Any]) -> dict[str, Any]:
    layer_name = args.get("layer_name", "")
    group_name = args.get("group_name", "")
    root = QgsProject.instance().layerTreeRoot()
    layer = _layer_by_name(layer_name)
    if layer is None:
        return {"error": f"图层 {layer_name} 不存在"}
    node = root.findLayer(layer.id())
    if node is None:
        return {"error": "图层树节点不存在"}
    target = root if not group_name else _find_group(root, group_name)
    if target is None:
        return {"error": f"目标分组 {group_name} 不存在"}
    # removeChildNode 会销毁原节点，必须先克隆再移动。
    parent = node.parent()
    moved_node = node.clone()
    if parent is not None:
        parent.removeChildNode(node)
    target.addChildNode(moved_node)
    return {"message": f"图层 {layer_name} 已移动到 {group_name or '根节点'}"}


@register_tool(SET_GROUP_VISIBILITY_SCHEMA)
def set_group_visibility(args: dict[str, Any]) -> dict[str, Any]:
    group_name = args.get("group_name", "")
    visible = args.get("visible", True)
    root = QgsProject.instance().layerTreeRoot()
    group = _find_group(root, group_name)
    if group is None:
        return {"error": f"分组 {group_name} 不存在"}
    group.setItemVisibilityCheckedRecursive(visible)
    return {"message": f"分组 {group_name} 可见性已设置为 {visible}"}


@register_tool(SET_GROUP_EXPANDED_SCHEMA)
def set_group_expanded(args: dict[str, Any]) -> dict[str, Any]:
    group_name = args.get("group_name", "")
    expanded = args.get("expanded", True)
    root = QgsProject.instance().layerTreeRoot()
    group = _find_group(root, group_name)
    if group is None:
        return {"error": f"分组 {group_name} 不存在"}
    group.setExpanded(expanded)
    return {"message": f"分组 {group_name} 已{'展开' if expanded else '折叠'}"}


# ---------------------------------------------------------------------------
# Extended layer tree tools
# ---------------------------------------------------------------------------

SET_LAYER_TREE_NODE_ORDER_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_tree_node_order",
        "description": "重新排序图层树分组中的子节点（按名称列表）。",
        "parameters": {
            "type": "object",
            "properties": {
                "group_name": {"type": "string", "description": "分组名称，留空为根节点"},
                "node_names": {
                    "type": "array",
                    "description": "子节点名称列表，按期望顺序排列",
                    "items": {"type": "string"},
                },
            },
            "required": ["node_names"],
        },
    },
}

CLONE_LAYER_GROUP_SCHEMA = {
    "type": "function",
    "function": {
        "name": "clone_layer_group",
        "description": "克隆指定分组及其所有子节点到新分组。",
        "parameters": {
            "type": "object",
            "properties": {
                "source_group_name": {"type": "string", "description": "源分组名称"},
                "target_group_name": {"type": "string", "description": "新分组名称"},
            },
            "required": ["source_group_name", "target_group_name"],
        },
    },
}

SET_LAYER_TREE_NODE_CUSTOM_PROPERTY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "set_layer_tree_node_custom_property",
        "description": "在图层树节点上设置自定义属性键值。",
        "parameters": {
            "type": "object",
            "properties": {
                "node_name": {"type": "string", "description": "节点名称"},
                "key": {"type": "string", "description": "属性键"},
                "value": {"type": "string", "description": "属性值"},
            },
            "required": ["node_name", "key", "value"],
        },
    },
}

GET_LAYER_TREE_NODE_CUSTOM_PROPERTY_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_layer_tree_node_custom_property",
        "description": "获取图层树节点的自定义属性值。",
        "parameters": {
            "type": "object",
            "properties": {
                "node_name": {"type": "string", "description": "节点名称"},
                "key": {"type": "string", "description": "属性键"},
                "default_value": {"type": "string", "description": "默认值"},
            },
            "required": ["node_name", "key"],
        },
    },
}


@register_tool(SET_LAYER_TREE_NODE_ORDER_SCHEMA)
def set_layer_tree_node_order(args: dict[str, Any]) -> dict[str, Any]:
    group_name = args.get("group_name", "")
    node_names = args.get("node_names", [])
    root = QgsProject.instance().layerTreeRoot()
    group = root if not group_name else _find_group(root, group_name)
    if group is None:
        return {"error": f"分组 {group_name} 不存在"}
    if not isinstance(node_names, list) or not node_names:
        return {"error": "node_names 不能为空"}
    # 名称是该接口的排序键，重名节点会产生歧义，拒绝静默错排。
    name_to_node: dict[str, Any] = {}
    for child in group.children():
        name = child.name()
        if name in name_to_node:
            return {"error": f"分组内存在重名节点，无法按名称排序: {name}"}
        name_to_node[name] = child
    unknown = [name for name in node_names if name not in name_to_node]
    if unknown:
        return {"error": f"以下节点不存在: {unknown}"}
    ordered = []
    for name in node_names:
        if name in name_to_node:
            ordered.append(name_to_node.pop(name))
    # Append remaining nodes not in the list
    ordered.extend(name_to_node.values())
    final_order = [node.name() for node in ordered]
    clones = [node.clone() for node in ordered]
    for node in ordered:
        group.removeChildNode(node)
    for clone in clones:
        group.addChildNode(clone)
    return {"message": "节点顺序已更新", "order": final_order}


@register_tool(CLONE_LAYER_GROUP_SCHEMA)
def clone_layer_group(args: dict[str, Any]) -> dict[str, Any]:
    source_name = args.get("source_group_name", "")
    target_name = args.get("target_group_name", "")
    root = QgsProject.instance().layerTreeRoot()
    source = _find_group(root, source_name)
    if source is None:
        return {"error": f"源分组 {source_name} 不存在"}
    if _find_group(root, target_name):
        return {"error": f"目标分组 {target_name} 已存在"}
    parent = source.parent() or root
    clone = source.clone()
    clone.setName(target_name)
    parent.addChildNode(clone)
    return {"message": "分组已克隆", "name": target_name}


@register_tool(SET_LAYER_TREE_NODE_CUSTOM_PROPERTY_SCHEMA)
def set_layer_tree_node_custom_property(args: dict[str, Any]) -> dict[str, Any]:
    node_name = args.get("node_name", "")
    key = args.get("key", "")
    value = args.get("value", "")
    root = QgsProject.instance().layerTreeRoot()
    node, parent = _find_node_parent(root, node_name)
    if node is None:
        return {"error": f"节点 {node_name} 不存在"}
    if hasattr(node, "setCustomProperty"):
        node.setCustomProperty(key, value)
        return {"message": "自定义属性已设置", "key": key, "value": value}
    return {"error": "该节点不支持自定义属性"}


@register_tool(GET_LAYER_TREE_NODE_CUSTOM_PROPERTY_SCHEMA)
def get_layer_tree_node_custom_property(args: dict[str, Any]) -> dict[str, Any]:
    node_name = args.get("node_name", "")
    key = args.get("key", "")
    default_value = args.get("default_value", "")
    root = QgsProject.instance().layerTreeRoot()
    node, parent = _find_node_parent(root, node_name)
    if node is None:
        return {"error": f"节点 {node_name} 不存在"}
    if hasattr(node, "customProperty"):
        value = node.customProperty(key, default_value)
        return {"key": key, "value": value}
    return {"error": "该节点不支持自定义属性"}
