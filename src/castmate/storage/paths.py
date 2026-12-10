from pathlib import Path

from platformdirs import user_data_path


APP_NAME = "CastMate"

# Platform-specific application data directory
DATA_DIR = user_data_path(
    appname=APP_NAME,
    appauthor=False,
)

DATABASE_DIR = DATA_DIR
DATABASE_PATH = DATABASE_DIR / "castmate.db"

PHOTOS_DIR = DATA_DIR / "photos"
BACKUPS_DIR = DATA_DIR / "backups"
LOGS_DIR = DATA_DIR / "logs"


def initialize_storage() -> None:
    """Create CastMate's required storage directories."""

    for directory in (
        DATA_DIR,
        PHOTOS_DIR,
        BACKUPS_DIR,
        LOGS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)