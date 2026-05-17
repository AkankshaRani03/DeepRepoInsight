import os
import shutil
import stat
from git import Repo
from app.config import REPO_STORAGE_PATH


def remove_readonly(func, path, _):
    """Handle permission errors during directory deletion."""
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass  # Ignore if we can't fix permission


def clone_repository(repo_url: str) -> str:
    """
    Clones a GitHub repository to local storage.
    Returns the local path to the cloned repo.
    """
    if not repo_url or not repo_url.startswith(("http://", "https://", "git@")):
        raise ValueError("Invalid repository URL. Please provide a valid Git URL.")

    try:
        # Extract repo name
        repo_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
        local_path = os.path.join(REPO_STORAGE_PATH, repo_name)

        # Remove existing repo if present
        if os.path.exists(local_path):
            print(f"🗑️  Removing existing repository: {repo_name}")
            shutil.rmtree(local_path, onerror=remove_readonly)

        print(f"📥 Cloning repository: {repo_url}")
        Repo.clone_from(repo_url, local_path)
        
        print(f"✅ Successfully cloned to: {local_path}")
        return local_path

    except Exception as e:
        print(f"❌ Clone failed: {str(e)}")
        raise Exception(f"Failed to clone repository: {str(e)}")