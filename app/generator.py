# app/generator.py

import logging
import torch
from sentence_transformers import util
from app.llm_loader import tokenizer, model, embed_model, device
from app.config import RELEVANCE_THRESHOLD
from fastapi.concurrency import run_in_threadpool

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def build_prompt(query: str, context_block: str) -> str:
    return (
        "You are an expert in answering a question strictly based on the provided context. "
        "Cite where it is written. If context is irrelevant or insufficient, say 'Not found in documents.'\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {query}\nAnswer:"
    )

def score_chunk(chunk: dict, query_embedding: torch.Tensor) -> float:
    chunk_embedding = embed_model.encode(chunk["metadata"]["text"], convert_to_tensor=True)
    return util.cos_sim(query_embedding, chunk_embedding).item()

def rerank_chunks(chunks: list[dict], query_embedding: torch.Tensor) -> list[dict]:
    # Encode chunk texts in bulk for better performance if possible, 
    # but for now we'll just score them individually with the pre-encoded query
    return sorted(chunks, key=lambda c: score_chunk(c, query_embedding), reverse=True)

@torch.no_grad()
def call_llm(prompt: str) -> str:
    try:
        logger.info("Starting LLM generation")
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048).to(device)
        logger.info(f"Input tokens length: {inputs['input_ids'].shape[1]}")
        # Increased max_new_tokens to 256 for better answers
        outputs = model.generate(**inputs, max_new_tokens=256, do_sample=False)
        reply = tokenizer.decode(outputs[0], skip_special_tokens=True)
        cleaned = reply.split("Answer:")[-1].strip()
        logger.info("LLM generation complete")
        return cleaned if cleaned else "Not found in documents."
    except Exception as e:
        logger.error(f"LLM error: {str(e)}")
        return "Not found in documents."

def is_context_relevant(ranked_chunks: list[dict], query_embedding: torch.Tensor, threshold: float = RELEVANCE_THRESHOLD) -> bool:
    if not ranked_chunks:
        return False
    chunk_embs = embed_model.encode([c["metadata"]["text"] for c in ranked_chunks], convert_to_tensor=True)
    similarities = util.cos_sim(query_embedding, chunk_embs).flatten()
    return max(similarities).item() > threshold

async def generate_answer_from_chunks(query: str, chunks: list[dict]) -> dict:
    logger.info("Starting answer generation")
    
    # 1. Encode query once
    query_embedding = await run_in_threadpool(embed_model.encode, query, convert_to_tensor=True)
    
    # 2. Rerank chunks using the pre-encoded query
    ranked = await run_in_threadpool(rerank_chunks, chunks, query_embedding)
    ranked = ranked[:8]
    
    if not ranked:
        return {"answer": "Not found in documents.", "citations": []}

    # 3. Check relevance
    relevant = await run_in_threadpool(is_context_relevant, ranked, query_embedding)
    if not relevant:
        return {
            "answer": "Not found in documents.",
            "citations": [
                {
                    "text": c["metadata"]["text"],
                    "source": c["metadata"]["filename"],
                    "similarity_score": c["similarity_score"]
                } for c in ranked[:5]
            ],
        }

    prompt = build_prompt(query, "\n\n".join(c["metadata"]["text"] for c in ranked))
    answer = await run_in_threadpool(call_llm, prompt)
    logger.info("Answer generated")
    
    citations = [
        {
            "text": c["metadata"]["text"],
            "source": c["metadata"]["filename"],
            "similarity_score": c["similarity_score"]
        } for c in ranked if c["similarity_score"] > RELEVANCE_THRESHOLD
    ]
    return {"answer": answer, "citations": citations}
