import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")  # default model

# Storage Paths
REPO_STORAGE_PATH = "repos"
REPORTS_PATH = "reports"

# Ensure directories exist
os.makedirs(REPO_STORAGE_PATH, exist_ok=True)
os.makedirs(REPORTS_PATH, exist_ok=True)

# Optional: Add max repo size limit (in MB) for safety
MAX_REPO_SIZE_MB = 50

print(f"✅ Config loaded - Repos will be stored in: ./{REPO_STORAGE_PATH}/")