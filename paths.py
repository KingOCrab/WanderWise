"""Resolve bundled resources and writable user-data paths.

When running from source, the database and exports stay in the project folder.
When running as a PyInstaller executable, persistent files go to the current
Windows user's Local AppData directory so the application works from protected
folders such as Program Files.
"""
from pathlib import Path
import os
import sys

APP_NAME = "WanderWise"
PROJECT_DIR = Path(__file__).resolve().parent

if getattr(sys, "frozen", False):
    # PyInstaller extracts bundled read-only resources here (also in --onefile).
    RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    APP_DIR = Path(sys.executable).resolve().parent

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        DATA_DIR = Path(local_app_data) / APP_NAME
    else:
        DATA_DIR = Path.home() / "AppData" / "Local" / APP_NAME
else:
    APP_DIR = PROJECT_DIR
    RESOURCE_DIR = PROJECT_DIR
    DATA_DIR = PROJECT_DIR

ASSET_DIR = RESOURCE_DIR / "assets"
DB_PATH = DATA_DIR / "travel_app.db"
EXPORT_DIR = DATA_DIR / "exports"
LOG_DIR = DATA_DIR / "logs"

# Create writable locations before database/export/log modules use them.
DATA_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
