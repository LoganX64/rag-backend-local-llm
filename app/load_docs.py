# app/load_docs.py

import faiss
from app.utils import load_documents_from_folder, chunk_text
from app.file_manager import get_user_upload_path, save_faiss_index_and_metadata
from app.llm_loader import embed_model
from app.config import CHUNK_SIZE, CHUNK_OVERLAP
import logging

logger = logging.getLogger(__name__)

def build_index_for_user(user_id: str):
    """
    Loads user's uploaded documents, splits them into chunks,
    generates embeddings, builds FAISS index, and stores metadata.
    """
    user_data_path = get_user_upload_path(user_id)
    logger.info(f"Loading documents for user: {user_id}")
    documents = [doc for doc in load_documents_from_folder(user_data_path) if doc["text"]]
    if not documents:
        logger.warning(f"No documents found for user: {user_id}")
        return

    all_chunks = []
    metadata = []

    for doc in documents:
        chunks = chunk_text(doc["text"], chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
        for i, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            metadata.append({
                "filename": doc["filename"],
                "chunk_id": i,
                "text": chunk
            })

    logger.info(f"Total chunks: {len(all_chunks)}")
    if not all_chunks:
        logger.warning("No chunks to embed. Skipping index build.")
        return

    try:
        logger.info(f"Generating embeddings...")
        embeddings = embed_model.encode(
            all_chunks,
            show_progress_bar=True,
            convert_to_numpy=True
        ).astype("float32")
        faiss.normalize_L2(embeddings)

        logger.info(f"Building FAISS index...")
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)

        # Save FAISS index and metadata
        save_faiss_index_and_metadata(index, metadata, user_id)

    except Exception as e:
        logger.error(f"Failed to build index for {user_id}: {e}")