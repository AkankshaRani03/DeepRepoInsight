import os
import ast


def analyze_repository_structure(repo_path: str) -> dict:
    """
    Performs static analysis on the repository and returns comprehensive metrics.
    """
    metrics = {
        "total_files": 0,
        "python_files": 0,
        "total_lines": 0,
        "functions": 0,
        "classes": 0,
        "imports": 0,
        "documented_functions": 0,
        "undocumented_functions": 0,
        "doc_coverage": 0,
        "avg_function_length": 0,   # New: added value
    }

    total_function_lines = 0

    for root, _, files in os.walk(repo_path):
        for file in files:
            metrics["total_files"] += 1

            if file.endswith(".py"):
                metrics["python_files"] += 1
                file_path = os.path.join(root, file)

                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        code = f.read()

                    metrics["total_lines"] += len(code.splitlines())

                    tree = ast.parse(code)

                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            metrics["functions"] += 1

                            # Count lines in function
                            if hasattr(node, 'end_lineno') and hasattr(node, 'lineno'):
                                func_lines = node.end_lineno - node.lineno + 1
                                total_function_lines += func_lines

                            if ast.get_docstring(node):
                                metrics["documented_functions"] += 1
                            else:
                                metrics["undocumented_functions"] += 1

                        elif isinstance(node, ast.ClassDef):
                            metrics["classes"] += 1

                        elif isinstance(node, (ast.Import, ast.ImportFrom)):
                            metrics["imports"] += 1

                except Exception:
                    # Skip files that can't be parsed (e.g. syntax errors, binary)
                    continue

    # Calculate documentation coverage
    if metrics["functions"] > 0:
        metrics["doc_coverage"] = round(
            (metrics["documented_functions"] / metrics["functions"]) * 100, 2
        )

    # Calculate average function length
    if metrics["functions"] > 0:
        metrics["avg_function_length"] = round(total_function_lines / metrics["functions"], 1)

    return metrics