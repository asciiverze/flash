import logging
import os
from pathlib import Path

# App-Verzeichnis
APP_DIR = Path(__file__).resolve().parent.parent  # von utils/logger.py -> src/
LOG_FILE = APP_DIR / "app.log"

# Logger konfigurieren
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

def get_logger(name=__name__):
    """Gibt einen Logger zurück"""
    return logging.getLogger(name)
