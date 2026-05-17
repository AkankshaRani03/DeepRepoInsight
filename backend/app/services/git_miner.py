from pydriller import Repository
from collections import defaultdict
import os


def analyze_git_history(repo_path: str) -> dict:
    """
    Analyzes Git history to compute churn metrics and identify hot files.
    Limits analysis to last 100 commits for performance.
    """
    total_commits = 0
    file_churn = defaultdict(int)          # Count modifications per file
    changed_files = set()

    try:
        repo = Repository(repo_path, only_no_merge=True)

        for commit in repo.traverse_commits():
            total_commits += 1

            # Safety limit
            if total_commits > 100:
                break

            for modified_file in commit.modified_files:
                if modified_file.new_path:
                    file_path = modified_file.new_path
                    changed_files.add(file_path)
                    file_churn[file_path] += 1   # Count changes per file

    except Exception as e:
        print(f"⚠️ Git analysis failed: {e}")
        return {
            "total_commits": 0,
            "active_files": 0,
            "churn_score": 0,
            "hot_files": []
        }

    active_files = len(changed_files)

    # Calculate overall churn score
    if active_files > 0:
        avg_churn = total_commits / active_files
        churn_score = round(avg_churn, 2)
    else:
        churn_score = 0

    # Identify hot files (most frequently changed)
    hot_files = sorted(
        [{"file": f, "churn": c} for f, c in file_churn.items()],
        key=lambda x: x["churn"],
        reverse=True
    )[:10]  # Top 10 hottest files

    return {
        "total_commits": total_commits,
        "active_files": active_files,
        "churn_score": churn_score,
        "hot_files": hot_files,
        "total_file_changes": sum(file_churn.values())
    }