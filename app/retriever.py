# app/retriever.py

import os
import faiss
import pickle
import numpy as np
from app.llm_loader import embed_model
from app.file_manager import get_faiss_index_path, get_metadata_path
from app.config import TOP_K_CHUNKS
import logging

logger = logging.getLogger(__name__)

def load_faiss_index_and_metadata(user_id: str):
    """
    Load FAISS index and metadata for a given user.
    """
    index_path = get_faiss_index_path(user_id)
    metadata_path = get_metadata_path(user_id)

    if not os.path.exists(index_path) or not os.path.exists(metadata_path):
        raise FileNotFoundError(f"Index or metadata not found for user {user_id}. Run build_index.py.")

    index = faiss.read_index(index_path)
    with open(metadata_path, "rb") as f:
        metadata = pickle.load(f)

    return index, metadata

def get_top_k_chunks(query: str, user_id: str, k: int = TOP_K_CHUNKS) -> list[dict]:
    """
    Retrieve top-k chunks for a given query using FAISS index.
    Returns a list of dictionaries containing metadata and similarity scores.
    """
    index, metadata = load_faiss_index_and_metadata(user_id)

    try:
        query_vec = embed_model.encode([query], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(query_vec)
    except Exception as e:
        logger.error(f"[ERROR] Failed to encode query: {str(e)}")
        return []

    distances, indices = index.search(query_vec, k)

    results = []
    for i, distance in zip(indices[0], distances[0]):
        if i < len(metadata):
            results.append({
                "metadata": metadata[i],
                "similarity_score": float(distance)
            })
        else:
            logger.error(f"[WARNING] Invalid index {i} returned by FAISS search for user {user_id}")

    return results
