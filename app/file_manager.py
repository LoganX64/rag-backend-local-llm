# app/file_manager.py

import os
import shutil
from datetime import datetime, timedelta
from typing import List
from fastapi import UploadFile
from app.config import UPLOADS_DIR, INDEX_DIR, EXPIRY_DURATION
import logging
import threading
import pickle
import faiss

file_lock = threading.Lock()
logger = logging.getLogger(__name__)

def ensure_directory(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return path

def get_user_upload_path(user_id: str) -> str:
    """
    Returns the directory path for a given user's uploaded files.
    Creates the directory if it doesn't exist.
    """
    return ensure_directory(os.path.join(UPLOADS_DIR, user_id))

def get_user_index_path(user_id: str) -> str:
    """
    Returns the directory path for a given user's index files.
    Creates the directory if it doesn't exist.
    """
    return ensure_directory(os.path.join(INDEX_DIR, user_id))


def get_faiss_index_path(user_id: str) -> str:
    """
    Returns the path to the FAISS index file for a given user.
    """
    return os.path.join(get_user_index_path(user_id), "faiss.index")

def get_metadata_path(user_id: str) -> str:
    """
    Returns the path to the metadata file for a given user.
    """
    return os.path.join(get_user_index_path(user_id), "metadata.pkl")

def save_faiss_index_and_metadata(index, metadata, user_id: str):
    try:
        faiss.write_index(index, get_faiss_index_path(user_id))
        with open(get_metadata_path(user_id), "wb") as f:
            pickle.dump(metadata, f)
        logger.info(f"FAISS index saved to: {get_faiss_index_path(user_id)}")
        logger.info(f"Metadata saved to: {get_metadata_path(user_id)}")
    except Exception as e:
        logger.error(f"Failed to save index and metadata for {user_id}: {e}")

def save_uploaded_files(user_id: str, files: List[UploadFile]) -> List[str]:
    """
    Saves uploaded files to the user's folder and returns the list of saved filenames.
    """
    saved_files = []
    user_path = get_user_upload_path(user_id)
    
    with file_lock:
        for file in files:
            file_path = os.path.join(user_path, file.filename)
            with open(file_path, "wb") as f:
                shutil.copyfileobj(file.file, f)
            saved_files.append(file.filename)

        return saved_files

def delete_user_files(user_id: str):
    """
    Deletes all uploaded files and index files for a given user.
    Used during logout or session cleanup.
    """
    with file_lock:
        for base_path in [UPLOADS_DIR, INDEX_DIR]:
            user_path = os.path.join(base_path, user_id)
            if os.path.exists(user_path):
                try:
                    shutil.rmtree(user_path)
                    logger.info(f"🧹 Deleted folder: {user_path}")
                except Exception as e:
                    logger.error(f"[ERROR] Failed to delete {user_path}: {e}")

def is_expired(path: str, expiry_duration: timedelta = EXPIRY_DURATION) -> bool:
    """
    Checks if a folder hasn't been modified OR accessed for the expiry duration.
    This helps prevent deleting active sessions that are only reading documents.
    """
    try:
        mtime = os.path.getmtime(path)
        atime = os.path.getatime(path)
        # We take the most recent of the two
        last_activity = max(mtime, atime)
        last_activity_dt = datetime.fromtimestamp(last_activity)
        return datetime.now() - last_activity_dt > expiry_duration
    except Exception:
        return False

def cleanup_stale_folders():
    """
    Deletes stale user folders in both uploads and index directories.
    """
    with file_lock:
        for base_path in [UPLOADS_DIR, INDEX_DIR]:
            if not os.path.exists(base_path):
                logger.info(f"[INFO] Skipping cleanup. Directory does not exist: {base_path}")
                continue
            for user_id in os.listdir(base_path):
                user_path = os.path.join(base_path, user_id)
                if os.path.isdir(user_path) and is_expired(user_path):
                    try:
                        shutil.rmtree(user_path)
                        logger.info(f"🧹 Deleted stale folder: {user_path}")
                    except Exception as e:
                        logger.error(f"[ERROR] Failed to delete {user_path}: {e}")