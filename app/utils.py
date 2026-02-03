import sys
from pathlib import Path
APP_NAME = "ContentEntriesApp"
def get_app_data_dir():
    """stores the app path in base """
    base = Path.home() / "AppData" / "Local" / APP_NAME
    base.mkdir(parents=True, exist_ok=True)
    return base

def get_db_path():
    """The content entries db path"""
    return get_app_data_dir() / "content_entries.db"
def is_frozen():
    """Check if the application is running in a frozen state (e.g., packaged with PyInstaller)."""
    return getattr(sys, 'frozen', False)

