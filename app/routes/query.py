# app/routes/query.py

import logging
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from app.retriever import get_top_k_chunks
from app.generator import generate_answer_from_chunks
from app.auth.dependencies import get_current_user # Assumes OAuth-based user session
from fastapi.concurrency import run_in_threadpool

router = APIRouter()

# Configure logger for this module
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    citations: list[dict]  # { "text": ..., "source": ... }

@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest, user=Depends(get_current_user)):
    query = request.query.strip()
    if not query:
        logger.warning("Empty query received from user %s", user["sub"])
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    user_id = str(user["sub"])  
    logger.info("Processing query for user=%s: '%s'", user_id, query)

    try:
        # 1. Retrieve top-k document chunks for this user
        chunks = await run_in_threadpool (get_top_k_chunks,query, user_id, 8)
        logger.info("Retrieved %d chunks for user=%s", len(chunks), user_id)

        if not chunks  :
            logger.warning("No document chunks found for user=%s", user_id)
            raise HTTPException(status_code=404, detail="No documents found. Please upload documents first.")

        # 2. Generate answer using re-ranked chunks and LLM
        response = await generate_answer_from_chunks(query, chunks)
        logger.info("Answer generated successfully for user=%s", user_id)
        return response

    except FileNotFoundError:
        logger.error("No uploaded documents found for user=%s", user_id, exc_info=True)
        raise HTTPException(status_code=404, detail="No uploaded documents found for your session.")
    except Exception as e:
        logger.exception("Error while processing query for user=%s", user_id)
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
