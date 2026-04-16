# app/background.py

import threading
import time
from app.file_manager import cleanup_stale_folders
from app.config import CLEANUP_INTERVAL_SECONDS
import logging

logger = logging.getLogger(__name__)

def run_cleanup_loop():
    while True:
        logger.info("🕒 Running background cleanup task...")
        cleanup_stale_folders()
        time.sleep(CLEANUP_INTERVAL_SECONDS)

def start_background_cleanup():
    thread = threading.Thread(target=run_cleanup_loop, daemon=True)
    thread.start()
    logger.info("✅ Background cleanup service started.")