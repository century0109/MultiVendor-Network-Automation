import logging
from pathlib import Path


# ============================================================
# LOG DIRECTORY
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = PROJECT_ROOT / "Logs"

LOG_DIR.mkdir(exist_ok=True)


# ============================================================
# LOG FILE
# ============================================================

LOG_FILE = LOG_DIR / "automation.log"


# ============================================================
# LOGGER CONFIGURATION
# ============================================================

logger = logging.getLogger("NetworkAutomation")

logger.setLevel(logging.INFO)


# Prevent duplicate handlers if the module is imported again
if not logger.handlers:

    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)

    logger.addHandler(file_handler)