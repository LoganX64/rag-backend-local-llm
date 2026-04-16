# auth/build_index.py

import os
import sys
import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
from app.utils import load_documents_from_folder, chunk_text

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"

# === Accept user_id as argument ===
if len(sys.argv) < 2:
    print("❌ Please provide user ID: python build_index.py <user_id>")
    sys.exit(1)

user_id = sys.argv[1]
DATA_DIR = os.path.join("data", "uploads", user_id)
INDEX_DIR = os.path.join("index", user_id)

print(f"🔍 Indexing documents for user: {user_id}")

# === Step 1: Load documents ===
documents = load_documents_from_folder(DATA_DIR)
if not documents:
    print("⚠️ No documents found.")
    sys.exit(0)

all_chunks, metadata = [], []

for doc in documents:
    chunks = chunk_text(doc["text"], CHUNK_SIZE, CHUNK_OVERLAP)
    for i, chunk in enumerate(chunks):
        all_chunks.append(chunk)
        metadata.append({
            "filename": doc["filename"],
            "chunk_id": i,
            "text": chunk
        })

print(f"🧩 Total chunks: {len(all_chunks)}")

# === Step 2: Embeddings ===
print(f"🧠 Embedding with model: {EMBED_MODEL_NAME}")
model = SentenceTransformer(EMBED_MODEL_NAME)
embeddings = model.encode(all_chunks, show_progress_bar=True, convert_to_numpy=True).astype("float32")
faiss.normalize_L2(embeddings)

# === Step 3: FAISS index ===
dimension = embeddings.shape[1]
index = faiss.IndexFlatIP(dimension)
index.add(embeddings)

# === Step 4: Save index ===
os.makedirs(INDEX_DIR, exist_ok=True)
faiss.write_index(index, os.path.join(INDEX_DIR, "faiss.index"))

with open(os.path.join(INDEX_DIR, "metadata.pkl"), "wb") as f:
    pickle.dump(metadata, f)

print(f"✅ Index saved to {INDEX_DIR}/faiss.index")
print(f"📝 Metadata saved to {INDEX_DIR}/metadata.pkl")
