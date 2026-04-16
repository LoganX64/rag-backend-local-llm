# app/summarizer.py

import torch
from app.llm_loader import tokenizer, model,device # ⬅️ Use shared LLM loader
from app.config import MAX_SUMMARY_PARAGRAPHS
import logging

logger = logging.getLogger(__name__)

@torch.no_grad()
def generate_summary(paragraphs: list[str]) -> str:
    if not paragraphs:
        return "No content available for summary."

    full_context = "\n\n".join(paragraphs[:MAX_SUMMARY_PARAGRAPHS])  # summarize only top 10
    prompt = (
        "You are a summarizer. Provide a clear and concise summary of the following document paragraphs.\n\n"
        f"{full_context}\n\nSummary:"
    )

    try:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048).to(device)
        outputs = model.generate(**inputs, max_new_tokens=150, do_sample=False)
        result = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return result.split("Summary:")[-1].strip()
    except Exception as e:
        logger.error(f"Summary failed: {str(e)}")
        return f"Summary failed: {str(e)}"
