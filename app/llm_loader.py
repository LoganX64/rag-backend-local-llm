# app/llm_loader.py

from app.config import EMBED_MODEL, MODEL_ID
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)  
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"Device selected: {device}")  

# Load LLM
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    torch_dtype="auto",
    low_cpu_mem_usage=True
).to(device)

# Load embedding model
embed_model = SentenceTransformer(EMBED_MODEL)