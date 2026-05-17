import os
import ast
from collections import defaultdict


def build_dependency_graph(repo_path: str, max_nodes: int = 45) -> dict:
    """
    Stable dependency graph - limited nodes + deduplicated links
    """
    nodes = []
    links = []
    module_map = {}
    import_count = defaultdict(int)
    seen_links = set()   # ← Prevents duplicate links

    # Collect Python files
    all_files = []
    for root, _, files in os.walk(repo_path):
        for file in files:
            if file.endswith(".py"):
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, repo_path)
                all_files.append((rel_path, file))

    all_files.sort(key=lambda x: (len(x[0].split(os.sep)), x[0]))
    selected_files = all_files[:45]   # ← Change to 35 or 30 if still bad

    for rel_path, file in selected_files:
        module_name = rel_path.replace("\\", "/").replace(".py", "").replace("/", ".")
        module_map[module_name] = rel_path

        nodes.append({
            "id": rel_path,
            "name": file,
            "full_path": rel_path,
            "weight": 1
        })

    # Build links
    for module_name, rel_path in module_map.items():
        full_path = os.path.join(repo_path, rel_path)
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read())

            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module:
                    _add_import_link(rel_path, node.module, module_map, links, import_count, seen_links)
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        _add_import_link(rel_path, alias.name, module_map, links, import_count, seen_links)
        except Exception:
            continue

    # Assign weights
    for n in nodes:
        n["weight"] = import_count.get(n["id"], 1)

    return {
        "nodes": nodes,
        "links": links,
        "total_files": len(all_files),
        "shown_nodes": len(nodes)
    }


def _add_import_link(source: str, target_module: str, module_map: dict, links: list, import_count: defaultdict, seen_links: set):
    """Add link only if not already present"""
    if target_module in module_map:
        target = module_map[target_module]
        link_key = (source, target)
        if link_key not in seen_links:
            seen_links.add(link_key)
            links.append({"source": source, "target": target})
            import_count[target] += 1
        return

    # Partial match
    for mod_name, mod_path in module_map.items():
        if mod_name.endswith("." + target_module) or target_module.endswith(mod_name.split(".")[-1]):
            link_key = (source, mod_path)
            if link_key not in seen_links:
                seen_links.add(link_key)
                links.append({"source": source, "target": mod_path})
                import_count[mod_path] += 1
            break